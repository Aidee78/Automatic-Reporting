from .application import ApplicationError


class MailError(ApplicationError):
    """
    Base class for workbook-related exceptions.
    """
    pass


class MailNotFoundError(MailError):
    """
    Raised when an operation requires an open workbook.
    """
    pass

