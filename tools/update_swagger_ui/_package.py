from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class SwaggerUiPackage:
    """A version of the package with Swagger UI in the npm registry."""

    version: str
    integrity: str

    @property
    def tag(self) -> str:
        """Tag of the version in the repository of Swagger UI, the version of the bundled files is stored like this."""
        return f"v{self.version}"
