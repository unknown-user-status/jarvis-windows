"""JARVIS Outlook Integration: Email and Calendar access via COM/Outlook."""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional, List

logger = logging.getLogger("jarvis.tools.outlook")

try:
    import win32com.client
    HAS_PYWIN32 = True
except ImportError:
    HAS_PYWIN32 = False
    logger.warning("pywin32 not installed. Outlook integration unavailable.")


class OutlookIntegration:
    """Windows Outlook integration for email and calendar."""

    def __init__(self):
        self._outlook = None
        self._namespace = None

    def _connect(self) -> bool:
        """Connect to Outlook application."""
        if not HAS_PYWIN32:
            return False

        try:
            self._outlook = win32com.client.Dispatch("Outlook.Application")
            self._namespace = self._outlook.GetNamespace("MAPI")
            return True
        except Exception as e:
            logger.error("Failed to connect to Outlook: %s", e)
            return False

    async def get_upcoming_events(self, days: int = 7) -> str:
        """Get upcoming calendar events."""
        if not self._connect():
            return "Outlook not available. Install Outlook and ensure pywin32 is installed."

        try:
            calendar = self._namespace.GetDefaultFolder(9)  # 9 = olFolderCalendar
            items = calendar.Items

            # Filter for events in the next N days
            start_date = datetime.now()
            end_date = start_date + timedelta(days=days)

            items.Sort("[Start]")
            items.IncludeRecurrences = True

            events = []
            for item in items:
                if item.Start >= start_date and item.Start <= end_date:
                    event_time = item.Start.strftime("%Y-%m-%d %H:%M")
                    events.append(f"{event_time}: {item.Subject}")
                    if len(events) >= 20:  # Limit to 20 events
                        break

            if not events:
                return f"No events found in the next {days} days."

            return f"Upcoming events (next {days} days):\n" + "\n".join(events)
        except Exception as e:
            logger.error("Failed to get calendar events: %s", e)
            return f"Error getting calendar events: {str(e)}"

    async def create_calendar_event(
        self,
        subject: str,
        start_time: str,
        duration_minutes: int = 60,
        body: str = "",
        location: str = ""
    ) -> str:
        """Create a calendar event."""
        if not self._connect():
            return "Outlook not available."

        try:
            calendar = self._namespace.GetDefaultFolder(9)
            appointment = calendar.Items.Add()

            appointment.Subject = subject
            appointment.Body = body
            appointment.Location = location

            # Parse start time (format: "YYYY-MM-DD HH:MM" or "HH:MM" for today)
            try:
                if ":" in start_time and "-" in start_time:
                    # Full datetime
                    appointment.Start = datetime.strptime(start_time, "%Y-%m-%d %H:%M")
                else:
                    # Time only, assume today
                    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
                    time_parts = start_time.split(":")
                    appointment.Start = today.replace(
                        hour=int(time_parts[0]),
                        minute=int(time_parts[1]) if len(time_parts) > 1 else 0
                    )
            except Exception as e:
                return f"Invalid start time format. Use 'YYYY-MM-DD HH:MM' or 'HH:MM': {str(e)}"

            appointment.Duration = duration_minutes
            appointment.Save()

            return f"Created calendar event: {subject} at {start_time}"
        except Exception as e:
            logger.error("Failed to create calendar event: %s", e)
            return f"Error creating calendar event: {str(e)}"

    async def get_recent_emails(self, count: int = 10) -> str:
        """Get recent emails from inbox."""
        if not self._connect():
            return "Outlook not available."

        try:
            inbox = self._namespace.GetDefaultFolder(6)  # 6 = olFolderInbox
            messages = inbox.Items
            messages.Sort("[ReceivedTime]", True)

            emails = []
            for i, message in enumerate(messages):
                if i >= count:
                    break

                sender = message.SenderEmailAddress
                subject = message.Subject
                received = message.ReceivedTime.strftime("%Y-%m-%d %H:%M")
                unread = " [UNREAD]" if message.UnRead else ""

                emails.append(f"{received}: {sender} - {subject}{unread}")

            if not emails:
                return "No emails found in inbox."

            return f"Recent {len(emails)} emails:\n" + "\n".join(emails)
        except Exception as e:
            logger.error("Failed to get recent emails: %s", e)
            return f"Error getting emails: {str(e)}"

    async def get_unread_count(self) -> str:
        """Get count of unread emails."""
        if not self._connect():
            return "Outlook not available."

        try:
            inbox = self._namespace.GetDefaultFolder(6)
            unread_count = inbox.UnReadItemCount

            return f"Unread emails: {unread_count}"
        except Exception as e:
            logger.error("Failed to get unread count: %s", e)
            return f"Error getting unread count: {str(e)}"

    async def search_emails(self, query: str, count: int = 10) -> str:
        """Search emails by subject or sender."""
        if not self._connect():
            return "Outlook not available."

        try:
            inbox = self._namespace.GetDefaultFolder(6)
            messages = inbox.Items

            # Simple filter by subject or sender
            messages.Sort("[ReceivedTime]", True)

            results = []
            for message in messages:
                if (query.lower() in message.Subject.lower() or
                    query.lower() in message.SenderEmailAddress.lower()):
                    sender = message.SenderEmailAddress
                    subject = message.Subject
                    received = message.ReceivedTime.strftime("%Y-%m-%d %H:%M")
                    results.append(f"{received}: {sender} - {subject}")

                    if len(results) >= count:
                        break

            if not results:
                return f"No emails found matching '{query}'."

            return f"Found {len(results)} emails matching '{query}':\n" + "\n".join(results)
        except Exception as e:
            logger.error("Failed to search emails: %s", e)
            return f"Error searching emails: {str(e)}"

    async def send_email(
        self,
        to: str,
        subject: str,
        body: str = "",
        cc: str = "",
        bcc: str = ""
    ) -> str:
        """Send an email."""
        if not self._connect():
            return "Outlook not available."

        try:
            mail = self._outlook.CreateItem(0)  # 0 = olMailItem

            mail.To = to
            mail.Subject = subject
            mail.Body = body
            if cc:
                mail.CC = cc
            if bcc:
                mail.BCC = bcc

            mail.Send()
            return f"Email sent to {to}"
        except Exception as e:
            logger.error("Failed to send email: %s", e)
            return f"Error sending email: {str(e)}"


# Global instance
_outlook_instance: Optional[OutlookIntegration] = None


def get_outlook() -> OutlookIntegration:
    """Get or create Outlook instance."""
    global _outlook_instance
    if _outlook_instance is None:
        _outlook_instance = OutlookIntegration()
    return _outlook_instance


# Async wrapper functions for tool registry
async def get_upcoming_events(days: int = 7) -> str:
    """Get upcoming calendar events."""
    outlook = get_outlook()
    return await outlook.get_upcoming_events(days)


async def create_calendar_event(
    subject: str,
    start_time: str,
    duration_minutes: int = 60,
    body: str = "",
    location: str = ""
) -> str:
    """Create a calendar event."""
    outlook = get_outlook()
    return await outlook.create_calendar_event(subject, start_time, duration_minutes, body, location)


async def get_recent_emails(count: int = 10) -> str:
    """Get recent emails from inbox."""
    outlook = get_outlook()
    return await outlook.get_recent_emails(count)


async def get_unread_count() -> str:
    """Get count of unread emails."""
    outlook = get_outlook()
    return await outlook.get_unread_count()


async def search_emails(query: str, count: int = 10) -> str:
    """Search emails by subject or sender."""
    outlook = get_outlook()
    return await outlook.search_emails(query, count)


async def send_email(
    to: str,
    subject: str,
    body: str = "",
    cc: str = "",
    bcc: str = ""
) -> str:
    """Send an email."""
    outlook = get_outlook()
    return await outlook.send_email(to, subject, body, cc, bcc)
