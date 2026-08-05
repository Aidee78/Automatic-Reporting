from .application import ApplicationError


class WorkbookError(ApplicationError):
    """
    Base class for workbook-related exceptions.
    """
    pass


class WorkbookNotFoundError(WorkbookError):
    """
    Raised when an operation requires an open workbook.
    """
    pass


class WorkbookNotOpenError(WorkbookError):
    """
    Raised when an operation requires an open workbook.
    """
    pass


class WorksheetNotFoundError(WorkbookError):
    """
    Raised when the requested worksheet cannot be found.
    """
    pass
