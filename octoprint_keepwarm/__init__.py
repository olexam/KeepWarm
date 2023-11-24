# coding=utf-8
from __future__ import absolute_import

### (Don't forget to remove me)
# This is a basic skeleton for your plugin's __init__.py. You probably want to adjust the class name of your plugin
# as well as the plugin mixins it's subclassing from. This is really just a basic skeleton to get you started,
# defining your plugin as a template plugin, settings and asset plugin. Feel free to add or remove mixins
# as necessary.
#
# Take a look at the documentation on what other plugin mixins are available.
import copy
import sys, traceback
import re, math
import time
import octoprint.plugin
from octoprint.util import RepeatedTimer

from octoprint.events import eventManager, Events

class KeepwarmPlugin(octoprint.plugin.SettingsPlugin,
    octoprint.plugin.AssetPlugin,
    octoprint.plugin.TemplatePlugin,
    octoprint.plugin.StartupPlugin,
    octoprint.plugin.ShutdownPlugin,
    octoprint.plugin.EventHandlerPlugin
):
    MINIMAL_SETPOINT_TEMPERATURE = 20
    def __init__(self):
        super().__init__()
        self._last_tool_temp_setpoint = None
        self._last_bed_temp_setpoint = None
        self.timer = None

    ##~~ SettingsPlugin mixin

    def fromTimer(self):
        self._logger.info("The Timer Has Fired")

    def on_after_startup(self):
        self._logger.info(
            "\n\nSafety Timeout set to: Version {1}, {0}\n\n".format(self._settings.get(["Time"]), self.version))
        self.timer = RepeatedTimer(1.0, self.fromTimer, run_first=True, )
        self.timer.start()
        # get the temperatures of the tools
        # temperatures = self._printer.get_current_temperatures()
        # self._logger.info("The Temperature is: %s" % temperatures)
        # self._logger.info("this is stuff: %s" % temperatures.keys())

    def get_settings_defaults(self):
        return {
            # put your plugin's default settings here
        }

    ##~~ AssetPlugin mixin

    def get_assets(self):
        # Define your plugin's asset files to automatically include in the
        # core UI here.
        return {
            "js": ["js/keepwarm.js"],
            "css": ["css/keepwarm.css"],
            "less": ["less/keepwarm.less"]
        }

    ##~~ Softwareupdate hook

    def get_update_information(self):
        # Define the configuration for your plugin to use with the Software Update
        # Plugin here. See https://docs.octoprint.org/en/master/bundledplugins/softwareupdate.html
        # for details.
        return {
            "keepwarm": {
                "displayName": "Keepwarm Plugin",
                "displayVersion": self._plugin_version,

                # version check: github repository
                "type": "github_release",
                "user": "olexam",
                "repo": "Octoprint-KeepWarm",
                "current": self._plugin_version,

                # update method: pip
                "pip": "https://github.com/olexam/Octoprint-KeepWarm/archive/{target_version}.zip",
            }
        }

    def do_preheat(self, nozzle, bed, chamber):
        nozzle_str = f"Nozzle: {nozzle} " if nozzle else ''
        bed_str = f"Bed: {bed} " if bed else ''
        chamber_str = f"Chamber: {chamber} " if chamber else ''
        self._logger.info(f"Pre-heating {nozzle_str}{bed_str}{chamber_str}")

        if nozzle:
            self._printer.commands(f"M104 S{int(nozzle)}")
        if bed:
            self._printer.commands(f"M140 S{int(bed)}")
        if chamber:
            self._printer.commands(f"M141 S{int(chamber)}")

    def on_event(self, event, payload):
        try:
            self._logger.info(f"Receive event {event} {payload}")
            # if event == Events.CONNECTED:
            #     if self._settings.get(["preheat_on_printer_connected"]):
            #         self._logger.info("Starting pre-heat on printer connected")
            #
            #         tool_setpoint = self._settings.get(["nozzle_setpoint_default"])
            #         if (self._settings.get(["use_last_used_tool_temperature"]) and self._last_tool_temp_setpoint > 0):
            #             tool_setpoint = self._last_tool_temp_setpoint
            #
            #         bed_setpoint = self._settings.get(["bed_setpoint_default"])
            #         if (self._settings.get(["use_last_used_bed_temperature"]) and self._last_bed_temp_setpoint > 0):
            #             bed_setpoint = self._last_bed_temp_setpoint
            #
            #         self.do_preheat(tool_setpoint,
            #                         bed_setpoint,
            #                         self._settings.get(["chamber_setpoint_default"]))
        except Exception as e:
            self._logger.error("TraceBack: {}".format(''.join(x for x in traceback.format_exception(*sys.exc_info()))))

    def on_temperatures_received(self, comm_instance, parsed_temperatures, *args, **kwargs):
        try:
            self._logger.info(f"Receive temperature {parsed_temperatures}")
            # last_bed_setpoint = self._last_bed_temp_setpoint
            # last_tool_setpoint = self._last_tool_temp_setpoint
            # if parsed_temperatures.get("B"):
            #     bed_target = parsed_temperatures.get("B")[-1]
            #     if bed_target >= self.MINIMAL_SETPOINT_TEMPERATURE:
            #         self._last_bed_temp_setpoint = bed_target
            #
            # if parsed_temperatures.get("T0"):
            #     tool_target = parsed_temperatures.get("T0")[-1]
            #     if tool_target >= self.MINIMAL_SETPOINT_TEMPERATURE:
            #         self._last_tool_temp_setpoint = tool_target
            #
            # if last_bed_setpoint != self._last_bed_temp_setpoint or last_tool_setpoint != self._last_tool_temp_setpoint:
            #     self._settings.set(["last_bed_temp_setpoint"], int(self._last_bed_temp_setpoint))
            #     self._settings.set(["last_tool_temp_setpoint"], int(self._last_tool_temp_setpoint))
            #     self._logger.debug(f"Stored last Received setpoints ({parsed_temperatures}). Last setpoints Bed: {self._last_bed_temp_setpoint}, Tool: {self._last_tool_temp_setpoint}")
        except Exception as e:
            self._logger.error("TraceBack: {}".format(''.join(x for x in traceback.format_exception(*sys.exc_info()))))

        return parsed_temperatures


# If you want your plugin to be registered within OctoPrint under a different name than what you defined in setup.py
# ("OctoPrint-PluginSkeleton"), you may define that here. Same goes for the other metadata derived from setup.py that
# can be overwritten via __plugin_xyz__ control properties. See the documentation for that.
__plugin_name__ = "KeepWarm Plugin"


# Set the Python version your plugin is compatible with below. Recommended is Python 3 only for all new plugins.
# OctoPrint 1.4.0 - 1.7.x run under both Python 3 and the end-of-life Python 2.
# OctoPrint 1.8.0 onwards only supports Python 3.
__plugin_pythoncompat__ = ">=3,<4"  # Only Python 3

def __plugin_load__():
    global __plugin_implementation__
    __plugin_implementation__ = KeepwarmPlugin()

    global __plugin_hooks__
    __plugin_hooks__ = {
        "octoprint.plugin.softwareupdate.check_config": __plugin_implementation__.get_update_information,
        "octoprint.comm.protocol.temperatures.received": __plugin_implementation__.on_temperatures_received
    }
