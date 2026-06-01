#!/usr/bin/env python3
"""DevVault CLI — Secrets management from the command line."""

import click
import httpx
import json
import os
import sys
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax

console = Console()
CONFIG_DIR = Path.home() / ".devvault"
CONFIG_FILE = CONFIG_DIR / "config.json"


def get_config() -> dict:
    """Load CLI configuration."""
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text())
    return {}


def save_config(config: dict):
    """Save CLI configuration."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(config, indent=2))


def get_client() -> httpx.Client:
    """Create an authenticated HTTP client."""
    config = get_config()
    base_url = config.get("base_url", "http://localhost:8000/api/v1")
    token = config.get("access_token")
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return httpx.Client(base_url=base_url, headers=headers, timeout=30)


def handle_error(resp: httpx.Response):
    """Handle API error responses."""
    if resp.status_code >= 400:
        try:
            detail = resp.json().get("detail", resp.text)
        except Exception:
            detail = resp.text
        console.print(f"[red]Error {resp.status_code}: {detail}[/red]")
        sys.exit(1)


# ── CLI root ──────────────────────────────────────────────────────────────────

@click.group()
@click.version_option(version="1.0.0", prog_name="devvault")
def cli():
    """DevVault — Secure secrets management CLI.

    Manage your secrets from the command line with end-to-end encryption.
    """
    pass


# ── Auth commands ─────────────────────────────────────────────────────────────

@cli.group()
def auth():
    """Authentication commands."""
    pass


@auth.command("login")
@click.option("--url", default="http://localhost:8000/api/v1", help="API base URL")
@click.option("--email", prompt=True, help="Email address")
@click.option("--password", prompt=True, hide_input=True, help="Password")
def login(url: str, email: str, password: str):
    """Authenticate with DevVault server."""
    with console.status("Authenticating..."):
        resp = httpx.post(f"{url}/auth/login", json={"email": email, "password": password})

    handle_error(resp)
    data = resp.json()
    config = get_config()
    config["base_url"] = url
    config["access_token"] = data["access_token"]
    config["refresh_token"] = data["refresh_token"]
    save_config(config)
    console.print("[green]✓[/green] Logged in successfully!")


@auth.command("logout")
def logout():
    """Clear local authentication."""
    config = get_config()
    config.pop("access_token", None)
    config.pop("refresh_token", None)
    save_config(config)
    console.print("[green]✓[/green] Logged out.")


@auth.command("status")
def auth_status():
    """Check authentication status."""
    client = get_client()
    config = get_config()
    if not config.get("access_token"):
        console.print("[yellow]Not authenticated[/yellow]")
        console.print("Run: devvault auth login")
        return

    resp = client.get("/auth/me")
    if resp.status_code == 200:
        user = resp.json()
        console.print(Panel(
            f"Email: {user.get('email')}\n"
            f"Name: {user.get('full_name')}\n"
            f"Server: {config.get('base_url')}",
            title="[bold green]Authenticated[/bold green]",
            border_style="green",
        ))
    else:
        console.print("[red]Token expired. Please re-login.[/red]")


# ── Secrets commands ──────────────────────────────────────────────────────────

@cli.group()
def secrets():
    """Secret management commands."""
    pass


@secrets.command("list")
@click.option("--environment", "-e", required=True, help="Environment ID")
@click.option("--search", "-s", default=None, help="Search query")
@click.option("--page", default=1, help="Page number")
@click.option("--page-size", default=50, help="Items per page")
def list_secrets(environment: str, search: str, page: int, page_size: int):
    """List secrets in an environment."""
    client = get_client()
    params = {
        "environment_id": environment,
        "page": page,
        "page_size": page_size,
    }
    if search:
        params["search"] = search

    resp = client.get("/secrets", params=params)
    handle_error(resp)
    data = resp.json()

    if not data.get("items"):
        console.print("[yellow]No secrets found[/yellow]")
        return

    table = Table(title=f"Secrets (Page {data['page']}, Total: {data['total']})")
    table.add_column("Key", style="cyan", no_wrap=True)
    table.add_column("Value", style="dim")
    table.add_column("Tags", style="green")
    table.add_column("Version", style="blue")
    table.add_column("Updated", style="dim")

    for secret in data["items"]:
        table.add_row(
            secret["key"],
            "••••••••",
            ", ".join(secret.get("tags", [])),
            str(secret.get("version_number", 1)),
            secret.get("updated_at", "")[:19],
        )

    console.print(table)


@secrets.command("get")
@click.option("--environment", "-e", required=True, help="Environment ID")
@click.argument("key")
@click.option("--reveal", is_flag=True, help="Reveal secret value")
def get_secret(environment: str, key: str, reveal: bool):
    """Get a secret value."""
    client = get_client()
    resp = client.get(f"/secrets/{key}", params={
        "environment_id": environment,
        "reveal": reveal,
    })
    handle_error(resp)
    secret = resp.json()

    if reveal:
        console.print(Panel(
            Syntax(secret["value"], "text", theme="monokai"),
            title=f"[bold]{secret['key']}[/bold]",
            border_style="green",
        ))
    else:
        console.print(Panel(
            f"Key: {secret['key']}\n"
            f"Value: ••••••••\n"
            f"Version: {secret.get('version_number', 1)}",
            title="[bold]Secret[/bold]",
        ))


@secrets.command("set")
@click.option("--environment", "-e", required=True, help="Environment ID")
@click.argument("key")
@click.argument("value")
@click.option("--description", "-d", default=None, help="Description")
@click.option("--tag", "-t", multiple=True, help="Tags (repeatable)")
@click.option("--rotation-days", default=None, type=int, help="Auto-rotation interval")
def set_secret(environment: str, key: str, value: str, description: str, tag: tuple, rotation_days: Optional[int]):
    """Create or update a secret."""
    client = get_client()
    data = {
        "environment_id": environment,
        "key": key,
        "value": value,
    }
    if description:
        data["description"] = description
    if tag:
        data["tags"] = list(tag)
    if rotation_days:
        data["rotation_days"] = rotation_days

    resp = client.post("/secrets", json=data)
    handle_error(resp)
    console.print(f"[green]✓[/green] Secret '{key}' created successfully!")


@secrets.command("delete")
@click.option("--environment", "-e", required=True, help="Environment ID")
@click.argument("key")
@click.confirmation_option(prompt="Are you sure you want to delete this secret?")
def delete_secret(environment: str, key: str):
    """Delete a secret."""
    client = get_client()
    resp = client.delete(f"/secrets/{key}", params={"environment_id": environment})
    handle_error(resp)
    console.print(f"[green]✓[/green] Secret '{key}' deleted.")


@secrets.command("import")
@click.option("--environment", "-e", required=True, help="Environment ID")
@click.argument("file", type=click.Path(exists=True))
@click.option("--format", "fmt", default="env", type=click.Choice(["env", "json"]))
def import_secrets(environment: str, file: str, fmt: str):
    """Import secrets from a .env or JSON file."""
    client = get_client()
    path = Path(file)
    content = path.read_text()

    secrets_list = []
    if fmt == "env":
        for line in content.split("\n"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                eq_idx = line.index("=")
                k = line[:eq_idx].strip()
                v = line[eq_idx + 1:].strip().strip('"').strip("'")
                secrets_list.append({"key": k, "value": v})
    elif fmt == "json":
        parsed = json.loads(content)
        secrets_list = [{"key": k, "value": str(v)} for k, v in parsed.items()]

    if not secrets_list:
        console.print("[yellow]No secrets found in file[/yellow]")
        return

    resp = client.post("/secrets/bulk-import", json={
        "environment_id": environment,
        "secrets": secrets_list,
    })
    handle_error(resp)
    data = resp.json()
    console.print(f"[green]✓[/green] Imported {data.get('imported', 0)} secrets!")


@secrets.command("export")
@click.option("--environment", "-e", required=True, help="Environment ID")
@click.option("--format", "fmt", default="env", type=click.Choice(["env", "json", "yaml"]))
@click.option("--output", "-o", default=None, help="Output file (default: stdout)")
def export_secrets(environment: str, fmt: str, output: Optional[str]):
    """Export secrets to a file."""
    client = get_client()
    resp = client.get(f"/secrets/export/{environment}", params={"format": fmt})
    handle_error(resp)

    content = resp.text
    if output:
        Path(output).write_text(content)
        console.print(f"[green]✓[/green] Exported to {output}")
    else:
        console.print(content)


# ── Environment commands ──────────────────────────────────────────────────────

@cli.group()
def environments():
    """Environment management commands."""
    pass


@environments.command("list")
@click.option("--project", "-p", required=True, help="Project ID")
def list_environments(project: str):
    """List environments in a project."""
    client = get_client()
    resp = client.get(f"/projects/{project}/environments")
    handle_error(resp)
    envs = resp.json()

    if not envs:
        console.print("[yellow]No environments found[/yellow]")
        return

    table = Table(title="Environments")
    table.add_column("Name", style="cyan")
    table.add_column("Slug", style="blue")
    table.add_column("Protected", style="yellow")

    for env in envs:
        table.add_row(
            env["name"],
            env["slug"],
            "🔒" if env.get("is_protected") else "—",
        )

    console.print(table)


@environments.command("create")
@click.option("--project", "-p", required=True, help="Project ID")
@click.argument("name")
@click.option("--slug", default=None, help="Environment slug")
@click.option("--protected", is_flag=True, help="Protect environment")
def create_environment(project: str, name: str, slug: Optional[str], protected: bool):
    """Create a new environment."""
    client = get_client()
    data = {"name": name, "slug": slug or name.lower().replace(" ", "-")}
    if protected:
        data["is_protected"] = True

    resp = client.post(f"/projects/{project}/environments", json=data)
    handle_error(resp)
    console.print(f"[green]✓[/green] Environment '{name}' created!")


# ── Project commands ──────────────────────────────────────────────────────────

@cli.group()
def projects():
    """Project management commands."""
    pass


@projects.command("list")
@click.option("--organization", "-o", required=True, help="Organization ID")
def list_projects(organization: str):
    """List projects in an organization."""
    client = get_client()
    resp = client.get(f"/organizations/{organization}/projects")
    handle_error(resp)
    data = resp.json()

    if not data.get("items"):
        console.print("[yellow]No projects found[/yellow]")
        return

    table = Table(title="Projects")
    table.add_column("Name", style="cyan")
    table.add_column("Slug", style="blue")
    table.add_column("Archived", style="dim")

    for p in data["items"]:
        table.add_row(p["name"], p["slug"], "Yes" if p.get("is_archived") else "No")

    console.print(table)


@projects.command("create")
@click.option("--organization", "-o", required=True, help="Organization ID")
@click.argument("name")
@click.option("--slug", default=None, help="Project slug")
@click.option("--description", "-d", default=None, help="Description")
def create_project(organization: str, name: str, slug: Optional[str], description: Optional[str]):
    """Create a new project."""
    client = get_client()
    data = {"name": name, "slug": slug or name.lower().replace(" ", "-")}
    if description:
        data["description"] = description

    resp = client.post(f"/organizations/{organization}/projects", json=data)
    handle_error(resp)
    console.print(f"[green]✓[/green] Project '{name}' created!")


# ── Entry point ──────────────────────────────────────────────────────────────

def main():
    cli()


if __name__ == "__main__":
    main()
