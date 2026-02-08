class BaseController:

    def execute(self, *args, **kwargs):
        raise NotImplementedError("Subclasses must implement this method")