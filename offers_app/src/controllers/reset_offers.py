class ResetOffers:
    def __init__(self, repository):
        self.repository = repository

    def execute(self) -> None:
        self.repository.reset()
