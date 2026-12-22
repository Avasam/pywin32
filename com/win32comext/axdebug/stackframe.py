"""Support for stack-frames.

Provides Implements a nearly complete wrapper for a stack frame.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, NoReturn

import pythoncom

from . import axdebug, expressions, gateways
from .util import RaiseNotImpl, _wrap, trace

if TYPE_CHECKING:
    from _typeshed import Incomplete
    from _win32typing import (
        PyIDebugCodeContext,
        PyIDebugProperty,
        PyIDebugStackFrame,
        PyIEnumDebugPropertyInfo,
        PyIEnumDebugStackFrames,
        PyIUnknown,
    )
    from typing_extensions import LiteralString


# def trace(*args):
#     pass


class EnumDebugStackFrames(gateways.EnumDebugStackFrames):
    """A class that given a debugger object, can return an enumerator
    of DebugStackFrame objects.
    """

    def __init__(self, debugger) -> None:
        infos = []
        frame = debugger.currentframe
        # print("Stack check")
        while frame:
            # print(" Checking frame", frame.f_code.co_filename, frame.f_lineno-1, frame.f_trace)
            # Get a DebugCodeContext for the stack frame.  If we fail, then it
            # is not debuggable, and therefore not worth displaying.
            cc = debugger.codeContainerProvider.FromFileName(frame.f_code.co_filename)
            if cc is not None:
                try:
                    address = frame.f_locals["__axstack_address__"]
                except KeyError:
                    # print("Couldn't find stack address for",frame.f_code.co_filename, frame.f_lineno-1)
                    # Use this one, even tho it is wrong :-(
                    address = axdebug.GetStackAddress()
                frameInfo = (
                    DebugStackFrame(frame, frame.f_lineno - 1, cc),
                    address,
                    address + 1,
                    0,
                    None,
                )
                infos.append(frameInfo)
            #     print("- Kept!")
            # else:
            #     print("- rejected")
            frame = frame.f_back

        gateways.EnumDebugStackFrames.__init__(self, infos, 0)

    # def __del__(self):
    #     print("EnumDebugStackFrames dying")

    def Next(
        self, count
    ) -> list[tuple[PyIDebugStackFrame, int, int, int, PyIUnknown | None]]:
        return gateways.EnumDebugStackFrames.Next(self, count)

    # def _query_interface_(self, iid):
    #     from win32com.util import IIDToInterfaceName

    #     print(f"EnumDebugStackFrames QI with {IIDToInterfaceName(iid)} ({iid})")
    #     return 0

    def _wrap(self, obj):
        # This enum returns a tuple, with 2 com objects in it.
        obFrame, mn, lm, fFinal, obFinal = obj
        obFrame = _wrap(obFrame, axdebug.IID_IDebugStackFrame)
        if obFinal:
            obFinal = _wrap(obFinal, pythoncom.IID_IUnknown)
        return obFrame, mn, lm, fFinal, obFinal


class DebugStackFrame(gateways.DebugStackFrame):
    def __init__(self, frame, lineno, codeContainer) -> None:
        self.frame = frame
        self.lineno = lineno
        self.codeContainer = codeContainer
        self.expressionContext: Incomplete = None

    # def __del__(self):
    #     print("DSF dying")

    def _query_interface_(self, iid):
        if iid == axdebug.IID_IDebugExpressionContext:
            if self.expressionContext is None:
                self.expressionContext = _wrap(
                    expressions.ExpressionContext(self.frame),
                    axdebug.IID_IDebugExpressionContext,
                )
            return self.expressionContext
        # from win32com.util import IIDToInterfaceName
        # print(f"DebugStackFrame QI with {IIDToInterfaceName(iid)} ({iid})")
        return 0

    #
    # The following need implementation
    def GetThread(self) -> NoReturn:
        """Returns the thread associated with this stack frame.

        Result must be a IDebugApplicationThread
        """
        RaiseNotImpl("GetThread")

    def GetCodeContext(self) -> PyIDebugCodeContext:
        offset = self.codeContainer.GetPositionOfLine(self.lineno)
        return self.codeContainer.GetCodeContextAtPosition(offset)

    #
    # The following are usefully implemented
    def GetDescriptionString(self, fLong) -> str:
        filename = self.frame.f_code.co_filename
        s = ""
        if False:  # fLong:
            s += filename
        if self.frame.f_code.co_name:
            s += self.frame.f_code.co_name
        else:
            s += "<lambda>"
        return s

    def GetLanguageString(self, fLong) -> LiteralString:
        if fLong:
            return "Python ActiveX Scripting Engine"
        else:
            return "Python"

    def GetDebugProperty(self) -> PyIDebugProperty:
        return _wrap(StackFrameDebugProperty(self.frame), axdebug.IID_IDebugProperty)


class DebugStackFrameSniffer:
    _public_methods_ = ["EnumStackFrames"]
    _com_interfaces_ = [axdebug.IID_IDebugStackFrameSniffer]

    def __init__(self, debugger) -> None:
        self.debugger = debugger
        trace("DebugStackFrameSniffer instantiated")

    # def __del__(self):
    #     print("DSFS dying")

    def EnumStackFrames(self) -> PyIEnumDebugStackFrames:
        trace("DebugStackFrameSniffer.EnumStackFrames called")
        return _wrap(
            EnumDebugStackFrames(self.debugger), axdebug.IID_IEnumDebugStackFrames
        )


class StackFrameDebugProperty:
    """A DebugProperty for a stack frame."""

    _com_interfaces_ = [axdebug.IID_IDebugProperty]
    _public_methods_ = [
        "GetPropertyInfo",
        "GetExtendedInfo",
        "SetValueAsString",
        "EnumMembers",
        "GetParent",
    ]

    def __init__(self, frame) -> None:
        self.frame = frame

    def GetPropertyInfo(self, dwFieldSpec, nRadix) -> NoReturn:
        RaiseNotImpl("StackFrameDebugProperty::GetPropertyInfo")

    def GetExtendedInfo(self) -> NoReturn:  ### Note - not in the framework.
        RaiseNotImpl("StackFrameDebugProperty::GetExtendedInfo")

    def SetValueAsString(self, value, radix) -> None:
        RaiseNotImpl("DebugProperty::SetValueAsString")

    def EnumMembers(self, dwFieldSpec, nRadix, iid) -> PyIEnumDebugPropertyInfo:
        print("EnumMembers", dwFieldSpec, nRadix, iid)
        from . import expressions

        return expressions.MakeEnumDebugProperty(
            self.frame.f_locals, dwFieldSpec, nRadix, iid, self.frame
        )

    def GetParent(self) -> NoReturn:
        # return IDebugProperty
        RaiseNotImpl("DebugProperty::GetParent")
