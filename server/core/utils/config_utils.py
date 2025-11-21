import os


def get_env_var(name: str, default: str | None = None) -> str:
    """Fetch an environment variable with optional default."""
    value = os.getenv(name)
    if value is None and default is not None:
        return default
    if value is None:
        raise EnvironmentError(f"Missing required environment variable: {name}")
    return value
