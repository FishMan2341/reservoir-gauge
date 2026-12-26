class GaugeError(Exception):
    """A problem the user can act on. The command line prints it without a traceback."""


class NotValidated(GaugeError):
    """The stored-energy method has not been shown to work at this plant."""
