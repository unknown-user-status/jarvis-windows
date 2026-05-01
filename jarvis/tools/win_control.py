"""JARVIS Windows Control Tools: PowerShell-based automation for Windows."""
import asyncio
import logging
import platform
import subprocess
from typing import Optional

logger = logging.getLogger("jarvis.tools.win_control")

# Blocked commands for safety
_BLOCKED_POWERSHELL_COMMANDS = [
    "shutdown", "restart", "logoff", "stop-computer",
    "restart-computer", "remove-item", "remove-itemproperty",
]

_PROTECTED_PROCESSES = [
    "system", "smss", "csrss", "wininit", "services", "lsass",
    "winlogon", "explorer", "dwm", "svchost",
]


def _is_powershell_safe(command: str) -> tuple[bool, str]:
    """Check if a PowerShell command is safe to execute."""
    command_lower = command.lower()

    for phrase in _BLOCKED_POWERSHELL_COMMANDS:
        if phrase in command_lower:
            return False, (
                f"Blocked: command contains '{phrase}'. "
                "JARVIS cannot shut down, restart, or delete system files. "
                "To shut down JARVIS itself, say 'quit JARVIS' or 'exit JARVIS'."
            )

    for proc in _PROTECTED_PROCESSES:
        if f"stop-process -name {proc}" in command_lower:
            return False, f"Blocked: cannot stop protected system process '{proc}'."

    return True, "OK"


async def run_powershell(command: str) -> str:
    """Execute a PowerShell command and return the output."""
    is_safe, reason = _is_powershell_safe(command)
    if not is_safe:
        logger.warning("Blocked PowerShell command: %s (reason: %s)", command[:200], reason)
        return f"Error: {reason}"

    try:
        process = await asyncio.create_subprocess_exec(
            "powershell", "-Command", command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=30.0)
        except asyncio.TimeoutError:
            process.kill()
            return "Error: PowerShell execution timed out (30s)"

        if process.returncode != 0:
            error = stderr.decode().strip()
            logger.error("PowerShell error: %s", error)
            return f"Error: {error}"

        return stdout.decode().strip()
    except Exception as e:
        logger.error("PowerShell execution failed: %s", e)
        return f"Error: {e}"


async def open_application(app_name: str) -> str:
    """Open a Windows application by name."""
    logger.info("Opening application: %s", app_name)

    # Try to start the application directly
    try:
        # Try common Windows applications
        app_commands = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "calc": "calc.exe",
            "chrome": "chrome.exe",
            "firefox": "firefox.exe",
            "edge": "msedge.exe",
            "explorer": "explorer.exe",
            "cmd": "cmd.exe",
            "powershell": "powershell.exe",
            "task manager": "taskmgr.exe",
            "taskmgr": "taskmgr.exe",
            "control panel": "control.exe",
            "settings": "ms-settings:",
            "notepad++": "notepad++.exe",
            "vs code": "code.exe",
            "visual studio code": "code.exe",
        }

        app_lower = app_name.lower()
        command = app_commands.get(app_lower, f"start {app_name}")

        process = await asyncio.create_subprocess_shell(
            command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        await asyncio.wait_for(process.communicate(), timeout=10.0)

        return f"Opened {app_name} successfully."
    except Exception as e:
        logger.error("Failed to open application: %s", e)
        return f"Failed to open {app_name}: {str(e)}"


async def close_application(app_name: str) -> str:
    """Close a Windows application by name."""
    logger.info("Closing application: %s", app_name)

    try:
        command = f"Get-Process | Where-Object {{$_.ProcessName -like '*{app_name}*'}} | Stop-Process -Force"
        result = await run_powershell(command)

        if result.startswith("Error"):
            # Try alternative method
            command = f"taskkill /IM {app_name}.exe /F"
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=10.0)

            if process.returncode != 0:
                error = stderr.decode().strip()
                return f"Failed to close {app_name}: {error}"

        return f"Closed {app_name} successfully."
    except Exception as e:
        logger.error("Failed to close application: %s", e)
        return f"Failed to close {app_name}: {str(e)}"


async def list_running_applications() -> str:
    """List all running applications."""
    logger.info("Listing running applications")

    try:
        command = "Get-Process | Select-Object ProcessName, CPU, WorkingSet | Format-Table -AutoSize"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to list applications: {result}"

        return result
    except Exception as e:
        logger.error("Failed to list applications: %s", e)
        return f"Failed to list applications: {str(e)}"


async def get_battery_status() -> str:
    """Get battery status and percentage."""
    logger.info("Getting battery status")

    try:
        command = "Get-CimInstance -ClassName Win32_Battery | Select-Object Status, EstimatedChargeRemaining, BatteryStatus"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return "Could not retrieve battery information. This system may not have a battery."

        return result
    except Exception as e:
        logger.error("Failed to get battery status: %s", e)
        return f"Failed to get battery status: {str(e)}"


async def get_system_info() -> str:
    """Get detailed system information."""
    logger.info("Getting system information")

    try:
        info = []
        info.append(f"OS: {platform.system()} {platform.release()}")
        info.append(f"Computer: {platform.node()}")
        info.append(f"Processor: {platform.processor()}")

        # Get CPU info
        command = "Get-CimInstance -ClassName Win32_Processor | Select-Object Name, NumberOfCores, MaxClockSpeed"
        cpu_info = await run_powershell(command)
        if not cpu_info.startswith("Error"):
            info.append(f"\nCPU:\n{cpu_info}")

        # Get RAM info
        command = "Get-CimInstance -ClassName Win32_PhysicalMemory | Measure-Object -Property Capacity -Sum"
        ram_info = await run_powershell(command)
        if not ram_info.startswith("Error"):
            info.append(f"\nRAM:\n{ram_info}")

        # Get disk info
        command = "Get-CimInstance -ClassName Win32_LogicalDisk | Select-Object DeviceID, VolumeName, Size, FreeSpace"
        disk_info = await run_powershell(command)
        if not disk_info.startswith("Error"):
            info.append(f"\nDisk:\n{disk_info}")

        return "\n".join(info)
    except Exception as e:
        logger.error("Failed to get system info: %s", e)
        return f"Failed to get system info: {str(e)}"


async def set_volume(level: int) -> str:
    """Set system volume (0-100)."""
    logger.info("Setting volume to: %d", level)

    if not 0 <= level <= 100:
        return "Error: Volume level must be between 0 and 100."

    try:
        # This requires additional setup, return a message for now
        return f"Volume control requires additional Windows API setup. Requested level: {level}%"
    except Exception as e:
        logger.error("Failed to set volume: %s", e)
        return f"Failed to set volume: {str(e)}"


async def get_volume() -> str:
    """Get current system volume."""
    logger.info("Getting current volume")

    try:
        return "Volume control requires additional Windows API setup."
    except Exception as e:
        logger.error("Failed to get volume: %s", e)
        return f"Failed to get volume: {str(e)}"


async def set_brightness(level: int) -> str:
    """Set screen brightness (0-100)."""
    logger.info("Setting brightness to: %d", level)

    if not 0 <= level <= 100:
        return "Error: Brightness level must be between 0 and 100."

    try:
        # This requires WMI brightness control
        command = f"(Get-WmiObject -Namespace root/wmi -Class WmiMonitorBrightnessMethods).wmisetbrightness(1,{level})"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Brightness control may not be supported on this system: {result}"

        return f"Brightness set to {level}%."
    except Exception as e:
        logger.error("Failed to set brightness: %s", e)
        return f"Failed to set brightness: {str(e)}"


async def get_clipboard_text() -> str:
    """Get text from clipboard."""
    logger.info("Getting clipboard text")

    try:
        command = "Get-Clipboard"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to get clipboard: {result}"

        return result if result else "Clipboard is empty or contains non-text data."
    except Exception as e:
        logger.error("Failed to get clipboard: %s", e)
        return f"Failed to get clipboard: {str(e)}"


async def set_clipboard_text(text: str) -> str:
    """Set text to clipboard."""
    logger.info("Setting clipboard text")

    try:
        command = f'Set-Clipboard -Value "{text}"'
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to set clipboard: {result}"

        return "Clipboard updated successfully."
    except Exception as e:
        logger.error("Failed to set clipboard: %s", e)
        return f"Failed to set clipboard: {str(e)}"


async def show_notification(title: str, message: str) -> str:
    """Show a Windows toast notification."""
    logger.info("Showing notification: %s", title)

    try:
        # Use PowerShell to show toast notification
        command = f'''
        Add-Type -AssemblyName Windows.UI.Notifications
        [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
        $template = [Windows.UI.Notifications.ToastTemplateType]::ToastText02
        $xml = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent($template)
        $textNodes = $xml.GetElementsByTagName("text")
        $textNodes[0].AppendChild($xml.CreateTextNode("{title}")) | Out-Null
        $textNodes[1].AppendChild($xml.CreateTextNode("{message}")) | Out-Null
        $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
        $notifier = [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("JARVIS")
        $notifier.Show($toast)
        '''
        result = await run_powershell(command)

        if result.startswith("Error"):
            # Fallback to simple message box
            command = f'''
            Add-Type -AssemblyName PresentationFramework
            [System.Windows.MessageBox]::Show("{message}", "{title}")
            '''
            result = await run_powershell(command)

        return "Notification displayed."
    except Exception as e:
        logger.error("Failed to show notification: %s", e)
        return f"Failed to show notification: {str(e)}"


async def get_cpu_usage() -> str:
    """Get current CPU usage percentage."""
    logger.info("Getting CPU usage")

    try:
        command = "Get-Counter '\\Processor(_Total)\\% Processor Time' -SampleInterval 1 | Select-Object -ExpandProperty CounterSamples | Select-Object -ExpandProperty CookedValue"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to get CPU usage: {result}"

        try:
            usage = float(result.strip())
            return f"CPU Usage: {usage:.1f}%"
        except ValueError:
            return f"CPU Usage: {result}"
    except Exception as e:
        logger.error("Failed to get CPU usage: %s", e)
        return f"Failed to get CPU usage: {str(e)}"


async def get_memory_usage() -> str:
    """Get current memory usage."""
    logger.info("Getting memory usage")

    try:
        command = "Get-CimInstance -ClassName Win32_OperatingSystem | Select-Object TotalVisibleMemorySize, FreePhysicalMemory"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to get memory usage: {result}"

        return result
    except Exception as e:
        logger.error("Failed to get memory usage: %s", e)
        return f"Failed to get memory usage: {str(e)}"


async def get_disk_usage() -> str:
    """Get disk usage statistics."""
    logger.info("Getting disk usage")

    try:
        command = "Get-CimInstance -ClassName Win32_LogicalDisk | Select-Object DeviceID, VolumeName, Size, FreeSpace, @{Name='UsedGB';Expression={[math]::Round(($_.Size - $_.FreeSpace) / 1GB, 2)}}, @{Name='FreeGB';Expression={[math]::Round($_.FreeSpace / 1GB, 2)}}"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to get disk usage: {result}"

        return result
    except Exception as e:
        logger.error("Failed to get disk usage: %s", e)
        return f"Failed to get disk usage: {str(e)}"


async def get_network_info() -> str:
    """Get network adapter information."""
    logger.info("Getting network info")

    try:
        command = "Get-CimInstance -ClassName Win32_NetworkAdapter | Where-Object {$_.NetEnabled -eq $true} | Select-Object Name, Speed, MACAddress | Format-Table -AutoSize"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to get network info: {result}"

        return result
    except Exception as e:
        logger.error("Failed to get network info: %s", e)
        return f"Failed to get network info: {str(e)}"


async def get_process_list() -> str:
    """Get detailed process list."""
    logger.info("Getting process list")

    try:
        command = "Get-Process | Select-Object Id, ProcessName, CPU, WorkingSet | Sort-Object CPU -Descending | Select-Object -First 20 | Format-Table -AutoSize"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to get process list: {result}"

        return result
    except Exception as e:
        logger.error("Failed to get process list: %s", e)
        return f"Failed to get process list: {str(e)}"


async def kill_process_by_name(process_name: str) -> str:
    """Kill a process by name (with safety checks)."""
    logger.info("Killing process: %s", process_name)

    # Protected processes
    protected = ["system", "smss", "csrss", "wininit", "services", "lsass", "winlogon", "explorer"]
    if process_name.lower() in protected:
        return f"Cannot kill protected system process: {process_name}"

    try:
        command = f"Get-Process -Name {process_name} -ErrorAction SilentlyContinue | Stop-Process -Force"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to kill process {process_name}: {result}"

        return f"Killed process: {process_name}"
    except Exception as e:
        logger.error("Failed to kill process: %s", e)
        return f"Failed to kill process {process_name}: {str(e)}"


async def empty_recycle_bin() -> str:
    """Empty the Windows recycle bin."""
    logger.info("Emptying recycle bin")

    try:
        command = "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to empty recycle bin: {result}"

        return "Recycle bin emptied successfully."
    except Exception as e:
        logger.error("Failed to empty recycle bin: %s", e)
        return f"Failed to empty recycle bin: {str(e)}"


async def get_wifi_status() -> str:
    """Get WiFi connection status."""
    logger.info("Getting WiFi status")

    try:
        command = "netsh wlan show interfaces"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to get WiFi status: {result}"

        return result
    except Exception as e:
        logger.error("Failed to get WiFi status: %s", e)
        return f"Failed to get WiFi status: {str(e)}"


async def list_installed_programs() -> str:
    """List installed programs (first 20)."""
    logger.info("Listing installed programs")

    try:
        command = "Get-ItemProperty 'HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*' | Select-Object DisplayName, DisplayVersion, Publisher | Sort-Object DisplayName | Select-Object -First 20"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to list programs: {result}"

        return result
    except Exception as e:
        logger.error("Failed to list programs: %s", e)
        return f"Failed to list programs: {str(e)}"


async def get_uptime() -> str:
    """Get system uptime."""
    logger.info("Getting system uptime")

    try:
        command = "Get-CimInstance -ClassName Win32_OperatingSystem | Select-Object LastBootUpTime, @{Name='Uptime';Expression={(Get-Date) - $_.LastBootUpTime}}"
        result = await run_powershell(command)

        if result.startswith("Error"):
            return f"Failed to get uptime: {result}"

        return result
    except Exception as e:
        logger.error("Failed to get uptime: %s", e)
        return f"Failed to get uptime: {str(e)}"
