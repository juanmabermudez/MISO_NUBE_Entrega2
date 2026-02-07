class CountOffers:
    def __init__(self, repository):
        self.repository = repository

    def execute(self) -> int:
        return self.repository.count()