class BaseUseCase:
    """Base use case class."""

    def execute(self, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003
        """Execute use case."""
        raise NotImplementedError
