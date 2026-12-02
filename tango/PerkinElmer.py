############################################################################
# This file is part of LImA, a Library for Image Acquisition
#
# Copyright (C) : 2009-2026
# European Synchrotron Radiation Facility
# BP 220, Grenoble 38043
# FRANCE
#
# This is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This software is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, see <http://www.gnu.org/licenses/>.
############################################################################

import tango
from tango import AttrWriteType, DevState
from tango.server import Device, attribute, command, device_property

from lima import core
from lima import perkinelmer as PerkinElmerModule
from lima.server import AttrHelper


class PerkinElmer(Device):

    core.DEB_CLASS(core.DebModule.DebModApplication, 'LimaCCDs')

    # ------------------------------------------------------------------
    #    Static properties
    # ------------------------------------------------------------------
    _PerkinElmerInterface = None
    """Reference to Lima PerkinElmer interface binding"""

    _CorrectionMode = {
        'NO': PerkinElmerModule.Interface.No,
        'OFFSET ONLY': PerkinElmerModule.Interface.OffsetOnly,
        'OFFSET AND GAIN': PerkinElmerModule.Interface.OffsetAndGain,
    }
    _KeepFirstImage = {'YES': True, 'NO': False}

    # ------------------------------------------------------------------
    #    Device initialization
    # ------------------------------------------------------------------
    @core.DEB_MEMBER_FUNCT
    def init_device(self):
        Device.init_device(self)
        self.set_state(DevState.ON)

    def delete_device(self):
        pass

    # ------------------------------------------------------------------
    #    Commands
    # ------------------------------------------------------------------
    @command(dtype_in=str, dtype_out=(str,))
    @core.DEB_MEMBER_FUNCT
    def getAttrStringValueList(self, attr_name):
        return AttrHelper.get_attr_string_value_list(self, attr_name)

    @command(dtype_in=(float,))
    @core.DEB_MEMBER_FUNCT
    def startAcqOffsetImage(self, nbImageNtime):
        nbImage = int(nbImageNtime[0])
        expTime = nbImageNtime[1]
        self._PerkinElmerInterface.startAcqOffsetImage(nbImage, expTime)

    @command(dtype_in=(float,))
    @core.DEB_MEMBER_FUNCT
    def startAcqGainImage(self, nbImageNtime):
        nbImage = int(nbImageNtime[0])
        expTime = nbImageNtime[1]
        self._PerkinElmerInterface.startAcqGainImage(nbImage, expTime)

    # ------------------------------------------------------------------
    #    Attributes fully dispatched by naming convention
    # ------------------------------------------------------------------
    _correction_mode_fget, _correction_mode_fset = AttrHelper.make_fget_fset(
        "correction_mode", lambda self: self._PerkinElmerInterface, enum=_CorrectionMode
    )
    correction_mode = attribute(
        dtype=str,
        access=AttrWriteType.READ_WRITE,
        fget=_correction_mode_fget,
        fset=_correction_mode_fset,
    )

    _gain_fget, _gain_fset = AttrHelper.make_fget_fset(
        "gain", lambda self: self._PerkinElmerInterface
    )
    gain = attribute(
        dtype=int,
        access=AttrWriteType.READ_WRITE,
        fget=_gain_fget,
        fset=_gain_fset,
    )

    _keep_first_image_fget, _keep_first_image_fset = AttrHelper.make_fget_fset(
        "keep_first_image", lambda self: self._PerkinElmerInterface, enum=_KeepFirstImage
    )
    keep_first_image = attribute(
        dtype=str,
        access=AttrWriteType.READ_WRITE,
        fget=_keep_first_image_fget,
        fset=_keep_first_image_fset,
    )


#----------------------------------------------------------------------------
# Plugins
#----------------------------------------------------------------------------

def get_control(_PerkinElmer=PerkinElmer, _Interface=PerkinElmerModule.Interface, **keys):
    interface = _PerkinElmer._PerkinElmerInterface
    if interface is None:
        interface = _Interface()
    _PerkinElmer._PerkinElmerInterface = interface
    return core.CtControl(interface)


def get_tango_specific_class_n_device():
    return PerkinElmer.TangoClassClass, PerkinElmer
