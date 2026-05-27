from fastapi import FastAPI


def create_app(title: str = "Core Data Layer API") -> FastAPI:
    """Shared FastAPI app factory for this phase."""
    app = FastAPI(title=title)
    return app


# Default shared app instance for simple imports.
app = create_app()


