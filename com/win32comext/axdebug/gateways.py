"""Classes which describe interfaces."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pythoncom
import win32com.server.connect
import winerror
from win32com.axdebug import axdebug
from win32com.server.exception import COMException
from win32com.server.util import ListEnumeratorGateway

from .util import RaiseNotImpl, _wrap

if TYPE_CHECKING:
    from collections.abc import Sequence

    from _typeshed import Incomplete
    from _win32typing import (
        PyIApplicationDebugger,
        PyIConnectionPoint,
        PyIConnectionPointContainer,
        PyIDebugApplicationNode,
        PyIDebugApplicationThread,
        PyIDebugCodeContext,
        PyIDebugDocument,
        PyIDebugDocumentContext,
        PyIDebugDocumentProvider,
        PyIDebugExpression,
        PyIDebugExpressionCallBack,
        PyIDebugProperty,
        PyIEnumDebugApplicationNodes,
        PyIEnumDebugCodeContexts,
        PyIEnumDebugExpressionContexts,
        PyIID,
        PyIRemoteDebugApplicationThread,
        PyIUnknown,
    )


class EnumDebugCodeContexts(ListEnumeratorGateway):
    """A class to expose a Python sequence as an EnumDebugCodeContexts

    Create an instance of this class passing a sequence (list, tuple, or
    any sequence protocol supporting object) and it will automatically
    support the EnumDebugCodeContexts interface for the object.

    """

    _com_interfaces_ = [axdebug.IID_IEnumDebugCodeContexts]


class EnumDebugStackFrames(ListEnumeratorGateway):
    """A class to expose a Python sequence as an EnumDebugStackFrames

    Create an instance of this class passing a sequence (list, tuple, or
    any sequence protocol supporting object) and it will automatically
    support the EnumDebugStackFrames interface for the object.

    """

    _com_interfaces_ = [axdebug.IID_IEnumDebugStackFrames]


class EnumDebugApplicationNodes(ListEnumeratorGateway):
    """A class to expose a Python sequence as an EnumDebugStackFrames

    Create an instance of this class passing a sequence (list, tuple, or
    any sequence protocol supporting object) and it will automatically
    support the EnumDebugApplicationNodes interface for the object.

    """

    _com_interfaces_ = [axdebug.IID_IEnumDebugApplicationNodes]


class EnumRemoteDebugApplications(ListEnumeratorGateway):
    _com_interfaces_ = [axdebug.IID_IEnumRemoteDebugApplications]


class EnumRemoteDebugApplicationThreads(ListEnumeratorGateway):
    _com_interfaces_ = [axdebug.IID_IEnumRemoteDebugApplicationThreads]


class DebugDocumentInfo:
    _public_methods_ = ["GetName", "GetDocumentClassId"]
    _com_interfaces_ = [axdebug.IID_IDebugDocumentInfo]

    def __init__(self) -> None:
        pass

    def GetName(self, dnt: int) -> str:
        """Get the one of the name of the document
        dnt -- DOCUMENTNAMETYPE
        """
        RaiseNotImpl("GetName")

    def GetDocumentClassId(self) -> PyIID | str:
        """
        Result must be an IID object (or string representing one).
        """
        RaiseNotImpl("GetDocumentClassId")


class DebugDocumentProvider(DebugDocumentInfo):
    _public_methods_ = [*DebugDocumentInfo._public_methods_, "GetDocument"]
    _com_interfaces_ = [
        *DebugDocumentInfo._com_interfaces_,
        axdebug.IID_IDebugDocumentProvider,
    ]

    def GetDocument(self) -> PyIDebugDocument:
        RaiseNotImpl("GetDocument")


class DebugApplicationNode(DebugDocumentProvider):
    """Provides the functionality of IDebugDocumentProvider, plus a context within a project tree."""

    _public_methods_ = (
        """EnumChildren GetParent SetDocumentProvider
                    Close Attach Detach""".split()
        + DebugDocumentProvider._public_methods_
    )
    _com_interfaces_ = [
        axdebug.IID_IDebugDocumentProvider,
        *DebugDocumentProvider._com_interfaces_,
    ]

    def __init__(self) -> None:
        DebugDocumentProvider.__init__(self)

    def EnumChildren(self) -> PyIEnumDebugApplicationNodes:
        RaiseNotImpl("EnumChildren")

    def GetParent(self) -> PyIDebugApplicationNode:
        RaiseNotImpl("GetParent")

    def SetDocumentProvider(self, pddp: PyIDebugDocumentProvider) -> None:
        RaiseNotImpl("SetDocumentProvider")

    def Close(self) -> None:
        RaiseNotImpl("Close")

    def Attach(self, parent: PyIDebugApplicationNode) -> None:
        RaiseNotImpl("Attach")

    def Detach(self) -> None:
        RaiseNotImpl("Detach")


class DebugApplicationNodeEvents:
    """Event interface for DebugApplicationNode object."""

    _public_methods_ = "onAddChild onRemoveChild onDetach".split()
    _com_interfaces_ = [axdebug.IID_IDebugApplicationNodeEvents]

    def __init__(self) -> None:
        pass

    def onAddChild(self, child: PyIDebugApplicationNode) -> None:
        RaiseNotImpl("onAddChild")

    def onRemoveChild(self, child: PyIDebugApplicationNode) -> None:
        RaiseNotImpl("onRemoveChild")

    def onDetach(self) -> None:
        RaiseNotImpl("onDetach")

    def onAttach(self, parent: PyIDebugApplicationNode) -> None:
        RaiseNotImpl("onAttach")


class DebugDocument(DebugDocumentInfo):
    """The base interface to all debug documents."""

    _public_methods_ = DebugDocumentInfo._public_methods_
    _com_interfaces_ = [axdebug.IID_IDebugDocument, *DebugDocumentInfo._com_interfaces_]


class DebugDocumentText(DebugDocument):
    """The interface to a text only debug document."""

    _com_interfaces_ = [axdebug.IID_IDebugDocumentText, *DebugDocument._com_interfaces_]
    _public_methods_ = [
        "GetDocumentAttributes",
        "GetSize",
        "GetPositionOfLine",
        "GetLineOfPosition",
        "GetText",
        "GetPositionOfContext",
        "GetContextOfPosition",
        *DebugDocument._public_methods_,
    ]

    def __init__(self) -> None:
        pass

    # IDebugDocumentText
    def GetDocumentAttributes(self) -> int:
        """Return value must be a TEXT_DOC_ATTR"""
        RaiseNotImpl("GetDocumentAttributes")

    def GetSize(self) -> tuple[int, int]:
        """Return value must be (numLines, numChars)"""
        RaiseNotImpl("GetSize")

    def GetPositionOfLine(self, cLineNumber) -> int:
        """Return value must be the character position of the start of the line"""
        RaiseNotImpl("GetPositionOfLine")

    def GetLineOfPosition(self, charPos) -> tuple[int, int]:
        """Return value must be (lineNo, offset), where offset is relative to the start of the line"""
        RaiseNotImpl("GetLineOfPosition")

    def GetText(
        self, charPos: int, maxChars: int, wantAttr: bool
    ) -> tuple[str, Sequence[int | tuple[int, int]] | None]:
        """wantAttr -- Should the function compute attributes.

        Return value must be (string, attribtues).  attributes may be
        None if(not wantAttr)
        """
        RaiseNotImpl("GetText")

    def GetPositionOfContext(
        self, debugDocumentContext: PyIDebugDocumentContext
    ) -> tuple[int, int]:
        """Return value must be (charPos, numChars)"""
        RaiseNotImpl("GetPositionOfContext")

    def GetContextOfPosition(
        self, charPos: int, maxChars: int
    ) -> PyIDebugDocumentContext:
        print(self)
        RaiseNotImpl("GetContextOfPosition")


class DebugDocumentTextExternalAuthor:
    """Allow external editors to edit file-based debugger documents, and to notify the document when the source file has been changed."""

    _public_methods_ = ["GetPathName", "GetFileName", "NotifyChanged"]
    _com_interfaces_ = [axdebug.IID_IDebugDocumentTextExternalAuthor]

    def __init__(self) -> None:
        pass

    def GetPathName(self) -> tuple[str, int]:
        """Return the full path (including file name) to the document's source file.

        Result must be (filename, fIsOriginal), where
        - if fIsOriginalPath is TRUE if the path refers to the original file for the document.
        - if fIsOriginalPath is FALSE if the path refers to a newly created temporary file.

        raise COMException(winerror.E_FAIL) if no source file can be created/determined.
        """
        RaiseNotImpl("GetPathName")

    def GetFileName(self) -> str:
        """Return just the name of the document, with no path information.  (Used for "Save As...")"""
        RaiseNotImpl("GetFileName")

    def NotifyChanged(self) -> None:
        """Notify the host that the document's source file has been saved and
        that its contents should be refreshed.
        """
        RaiseNotImpl("NotifyChanged")


class DebugDocumentTextEvents:
    _public_methods_ = """onDestroy onInsertText onRemoveText
              onReplaceText onUpdateTextAttributes
              onUpdateDocumentAttributes""".split()
    _com_interfaces_ = [axdebug.IID_IDebugDocumentTextEvents]

    def __init__(self) -> None:
        pass

    def onDestroy(self) -> None:
        RaiseNotImpl("onDestroy")

    def onInsertText(self, cCharacterPosition, cNumToInsert) -> None:
        RaiseNotImpl("onInsertText")

    def onRemoveText(self, cCharacterPosition, cNumToRemove) -> None:
        RaiseNotImpl("onRemoveText")

    def onReplaceText(self, cCharacterPosition, cNumToReplace) -> None:
        RaiseNotImpl("onReplaceText")

    def onUpdateTextAttributes(self, cCharacterPosition, cNumToUpdate) -> None:
        RaiseNotImpl("onUpdateTextAttributes")

    def onUpdateDocumentAttributes(self, textdocattr: int) -> None:
        """textdocattr -- TEXT_DOC_ATTR"""
        RaiseNotImpl("onUpdateDocumentAttributes")


class DebugDocumentContext:
    _public_methods_ = ["GetDocument", "EnumCodeContexts"]
    _com_interfaces_ = [axdebug.IID_IDebugDocumentContext]

    def __init__(self) -> None:
        pass

    def GetDocument(self) -> PyIDebugDocument:
        RaiseNotImpl("GetDocument")

    def EnumCodeContexts(self) -> PyIEnumDebugCodeContexts:
        RaiseNotImpl("EnumCodeContexts")


class DebugCodeContext:
    _public_methods_ = ["GetDocumentContext", "SetBreakPoint"]
    _com_interfaces_ = [axdebug.IID_IDebugCodeContext]

    def __init__(self) -> None:
        pass

    def GetDocumentContext(self) -> PyIDebugDocumentContext:
        RaiseNotImpl("GetDocumentContext")

    def SetBreakPoint(self, bps: int) -> None:
        """bps -- one of the axdebug.BREAKPOINT_* constants"""
        RaiseNotImpl("SetBreakPoint")


class DebugStackFrame:
    """Abstraction representing a logical stack frame on the stack of a thread."""

    _public_methods_ = [
        "GetCodeContext",
        "GetDescriptionString",
        "GetLanguageString",
        "GetThread",
        "GetDebugProperty",
    ]
    _com_interfaces_ = [axdebug.IID_IDebugStackFrame]

    def __init__(self) -> None:
        pass

    def GetCodeContext(self) -> PyIDebugCodeContext:
        """Returns the current code context associated with the stack frame."""
        RaiseNotImpl("GetCodeContext")

    def GetDescriptionString(self, fLong) -> str:
        """Returns a textual description of the stack frame.

        fLong -- A flag indicating if the long name is requested.
        """
        RaiseNotImpl("GetDescriptionString")

    def GetLanguageString(self, fLong) -> str:
        """Returns a short or long textual description of the language.

        fLong -- A flag indicating if the long name is requested.
        """
        RaiseNotImpl("GetLanguageString")

    def GetThread(self) -> PyIDebugApplicationThread:
        """Returns the thread associated with this stack frame."""
        RaiseNotImpl("GetThread")

    def GetDebugProperty(self) -> PyIDebugProperty:
        RaiseNotImpl("GetDebugProperty")


class DebugDocumentHost:
    """The interface from the IDebugDocumentHelper back to
    the smart host or language engine.  This interface
    exposes host specific functionality such as syntax coloring.
    """

    _public_methods_ = [
        "GetDeferredText",
        "GetScriptTextAttributes",
        "OnCreateDocumentContext",
        "GetPathName",
        "GetFileName",
        "NotifyChanged",
    ]
    _com_interfaces_ = [axdebug.IID_IDebugDocumentHost]

    def __init__(self) -> None:
        pass

    def GetDeferredText(
        self, dwTextStartCookie, maxChars, bWantAttr: bool
    ) -> tuple[str, Sequence[int | tuple[int, int]] | None]:
        RaiseNotImpl("GetDeferredText")

    def GetScriptTextAttributes(
        self, codeText, delimterText, flags
    ) -> Sequence[int | tuple[int, int]]:
        """Return value must be an attribute sequence of same "length" as the code."""
        RaiseNotImpl("GetScriptTextAttributes")

    def OnCreateDocumentContext(self) -> PyIUnknown:
        """Return value must be the outer (controlling) unknown for the new document context"""
        RaiseNotImpl("OnCreateDocumentContext")

    def GetPathName(self) -> tuple[str, int]:
        """Return the full path (including file name) to the document's source file.

        Return value must be (filename, fIsOriginal), where fIsOriginal is
        - TRUE if the path refers to the original file for the document.
        - FALSE if the path refers to a newly created temporary file.

        raise COMException(scode=E_FAIL) if no source file can be created/determined.
        """
        RaiseNotImpl("GetPathName")

    def GetFileName(self) -> str:
        """Return just the name of the document, with no path information."""
        RaiseNotImpl("GetFileName")

    def NotifyChanged(self) -> None:
        RaiseNotImpl("NotifyChanged")


# Additional gateway related functions.


class DebugDocumentTextConnectServer:
    _public_methods_ = (
        win32com.server.connect.IConnectionPointContainer_methods
        + win32com.server.connect.IConnectionPoint_methods
    )
    _com_interfaces_ = [
        pythoncom.IID_IConnectionPoint,
        pythoncom.IID_IConnectionPointContainer,
    ]

    # IConnectionPoint interfaces
    def __init__(self) -> None:
        self.cookieNo = -1
        self.connections: dict[int, Incomplete] = {}

    def EnumConnections(self) -> None:
        RaiseNotImpl("EnumConnections")

    def GetConnectionInterface(self) -> PyIID:
        RaiseNotImpl("GetConnectionInterface")

    def GetConnectionPointContainer(self) -> PyIConnectionPointContainer:
        return _wrap(self, pythoncom.IID_IConnectionPointContainer)

    def Advise(self, pUnk) -> int:
        """Creates a connection to the client.

        Return value is the cookie to pass to Unadvise
        """
        # Simply allocate a new cookie, find the clients interface, and store it in a dictionary.
        interface = pUnk.QueryInterface(axdebug.IID_IDebugDocumentTextEvents, 1)
        self.cookieNo += 1
        self.connections[self.cookieNo] = interface
        return self.cookieNo

    def Unadvise(self, cookie) -> COMException | None:
        """Destroy the connection identified by a cookie returned from Advise"""
        # Simply delete interface from the map.
        try:
            del self.connections[cookie]
        except KeyError:
            return COMException(scode=winerror.E_UNEXPECTED)
        return None

    # IConnectionPointContainer interfaces
    def EnumConnectionPoints(self) -> None:
        RaiseNotImpl("EnumConnectionPoints")

    def FindConnectionPoint(self, iid) -> PyIConnectionPoint:
        """Find a connection we support.  Only support the single event interface (IDebugDocumentTextEvents)."""
        if iid == axdebug.IID_IDebugDocumentTextEvents:
            return _wrap(self, pythoncom.IID_IConnectionPoint)
        raise COMException(scode=winerror.E_NOINTERFACE)  # ??


class RemoteDebugApplicationEvents:
    _public_methods_ = [
        "OnConnectDebugger",
        "OnDisconnectDebugger",
        "OnSetName",
        "OnDebugOutput",
        "OnClose",
        "OnEnterBreakPoint",
        "OnLeaveBreakPoint",
        "OnCreateThread",
        "OnDestroyThread",
        "OnBreakFlagChange",
    ]
    _com_interfaces_ = [axdebug.IID_IRemoteDebugApplicationEvents]

    def OnConnectDebugger(self, appDebugger: PyIApplicationDebugger) -> None:
        RaiseNotImpl("OnConnectDebugger")

    def OnDisconnectDebugger(self) -> None:
        RaiseNotImpl("OnDisconnectDebugger")

    def OnSetName(self, name) -> None:
        RaiseNotImpl("OnSetName")

    def OnDebugOutput(self, string) -> None:
        RaiseNotImpl("OnDebugOutput")

    def OnClose(self) -> None:
        RaiseNotImpl("OnClose")

    def OnEnterBreakPoint(self, rdat: PyIRemoteDebugApplicationThread) -> None:
        RaiseNotImpl("OnEnterBreakPoint")

    def OnLeaveBreakPoint(self, rdat: PyIRemoteDebugApplicationThread) -> None:
        RaiseNotImpl("OnLeaveBreakPoint")

    def OnCreateThread(self, rdat: PyIRemoteDebugApplicationThread) -> None:
        RaiseNotImpl("OnCreateThread")

    def OnDestroyThread(self, rdat: PyIRemoteDebugApplicationThread) -> None:
        RaiseNotImpl("OnDestroyThread")

    def OnBreakFlagChange(
        self, abf: int, rdat: PyIRemoteDebugApplicationThread
    ) -> None:
        """abf -- one of the axdebug.APPBREAKFLAGS constants"""
        RaiseNotImpl("OnBreakFlagChange")


class DebugExpressionContext:
    _public_methods_ = ["ParseLanguageText", "GetLanguageInfo"]
    _com_interfaces_ = [axdebug.IID_IDebugExpressionContext]

    def __init__(self) -> None:
        pass

    def ParseLanguageText(self, code, radix, delim, flags) -> PyIDebugExpression | None:
        RaiseNotImpl("ParseLanguageText")

    def GetLanguageInfo(self) -> tuple[str, PyIID | str]:
        """
        result is (string langName, iid langId)
        """
        RaiseNotImpl("GetLanguageInfo")


class DebugExpression:
    _public_methods_ = [
        "Start",
        "Abort",
        "QueryIsComplete",
        "GetResultAsString",
        "GetResultAsDebugProperty",
    ]
    _com_interfaces_ = [axdebug.IID_IDebugExpression]

    def Start(self, callback: PyIDebugExpressionCallBack) -> None:
        RaiseNotImpl("Start")

    def Abort(self) -> None:
        RaiseNotImpl("Abort")

    def QueryIsComplete(self) -> int | None:
        RaiseNotImpl("QueryIsComplete")

    def GetResultAsString(self) -> tuple[int, str]:
        RaiseNotImpl("GetResultAsString")

    def GetResultAsDebugProperty(self) -> tuple[int, PyIDebugProperty]:
        RaiseNotImpl("GetResultAsDebugProperty")


class ProvideExpressionContexts:
    _public_methods_ = ["EnumExpressionContexts"]
    _com_interfaces_ = [axdebug.IID_IProvideExpressionContexts]

    def EnumExpressionContexts(self) -> PyIEnumDebugExpressionContexts | None:
        RaiseNotImpl("EnumExpressionContexts")
