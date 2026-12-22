"""Management of documents for AXDebugging."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pythoncom
import win32api
from win32com.server.util import unwrap

from . import axdebug, gateways
from .util import _wrap, trace

if TYPE_CHECKING:
    from _typeshed import Incomplete
    from _win32typing import PyIDebugDocument, PyIDebugDocumentContext, PyIID
    from typing_extensions import LiteralString

    from .codecontainer import SourceCodeContainer

# def trace(*args):
#     pass


def GetGoodFileName(fname: str) -> str:
    if fname[0] != "<":
        return win32api.GetFullPathName(fname)  # type: ignore[no-any-return]
    return fname


class DebugDocumentProvider(gateways.DebugDocumentProvider):
    # TODO: Fix in typeshed's _win32typing.pyi, PyIDebugDocument should derive from PyIDebugDocumentInfo,
    # whose GetName should take a DOCUMENTNAMETYPE and return a str
    def __init__(self, doc: PyIDebugDocument) -> None:
        self.doc = doc

    def GetName(self, dnt) -> str:
        return self.doc.GetName(dnt)  # type: ignore[no-any-return]

    def GetDocumentClassId(self) -> PyIID | str:
        return self.doc.GetDocumentClassId()

    def GetDocument(self) -> PyIDebugDocument:
        return self.doc


class DebugDocumentText(gateways.DebugDocumentText):
    """A class which implements a DebugDocumentText,
    using the functionality provided by a codeContainer"""

    _com_interfaces_ = (
        gateways.DebugDocumentInfo._com_interfaces_
        + gateways.DebugDocumentText._com_interfaces_
        + gateways.DebugDocument._com_interfaces_
    )
    _public_methods_ = (
        gateways.DebugDocumentInfo._public_methods_
        + gateways.DebugDocumentText._public_methods_
        + gateways.DebugDocument._public_methods_
    )

    def __init__(self, codeContainer: SourceCodeContainer) -> None:
        gateways.DebugDocumentText.__init__(self)
        gateways.DebugDocumentInfo.__init__(self)
        gateways.DebugDocument.__init__(self)
        self.codeContainer = codeContainer

    def _Close(self):
        self.docContexts = None
        # self.codeContainer._Close()
        self.codeContainer = None

    # IDebugDocumentInfo
    def GetName(self, dnt) -> str:
        return self.codeContainer.GetName(dnt)

    def GetDocumentClassId(self) -> LiteralString:
        return "{DF630910-1C1D-11d0-AE36-8C0F5E000000}"

    # IDebugDocument has no methods!
    #

    # IDebugDocumentText methods.
    # def GetDocumentAttributes(self) -> int: ...
    def GetSize(self) -> tuple[int, int]:
        # trace("GetSize")
        return self.codeContainer.GetNumLines(), self.codeContainer.GetNumChars()

    def GetPositionOfLine(self, cLineNumber) -> int:
        return self.codeContainer.GetPositionOfLine(cLineNumber)

    def GetLineOfPosition(self, charPos) -> tuple[int, int]:
        return self.codeContainer.GetLineOfPosition(charPos)

    def GetText(
        self, charPos, maxChars, wantAttr
    ) -> tuple[str, list[int | tuple[int, int]]]:
        # Get all the attributes, else the tokenizer will get upset.
        # XXX - not yet!
        # trace("GetText", charPos, maxChars, wantAttr)
        cont = self.codeContainer
        attr = cont.GetSyntaxColorAttributes()
        return cont.GetText(), attr

    def GetPositionOfContext(self, context) -> tuple[int, int]:
        trace("GetPositionOfContext", context)
        context = unwrap(context)
        return context.offset, context.length

    def GetContextOfPosition(
        self, charPos: int, maxChars: int
    ) -> PyIDebugDocumentContext:
        # Make one
        doc = _wrap(self, axdebug.IID_IDebugDocument)
        rc = self.codeContainer.GetCodeContextAtPosition(charPos)
        return rc.QueryInterface(axdebug.IID_IDebugDocumentContext)


class CodeContainerProvider:
    """An abstract Python class which provides code containers!

    Given a Python file name (as the debugger knows it by) this will
    return a CodeContainer interface suitable for use.

    This provides a simple base implementation that simply supports
    a dictionary of nodes and providers.
    """

    def __init__(self) -> None:
        self.ccsAndNodes: dict[str, tuple[SourceCodeContainer, Incomplete]] = {}

    def AddCodeContainer(self, cc, node=None) -> None:
        fname = GetGoodFileName(cc.fileName)
        self.ccsAndNodes[fname] = cc, node

    def FromFileName(self, fname) -> SourceCodeContainer | None:
        cc, node = self.ccsAndNodes.get(GetGoodFileName(fname), (None, None))
        # if cc is None:
        #     print(f"FromFileName for {fname} returning None")
        return cc

    def Close(self) -> None:
        for cc, node in self.ccsAndNodes.values():
            try:
                # Must close the node before closing the provider
                # as node may make calls on provider (eg Reset breakpoints etc)
                if node is not None:
                    node.Close()
                cc._Close()
            except pythoncom.com_error:
                pass
        self.ccsAndNodes = {}
