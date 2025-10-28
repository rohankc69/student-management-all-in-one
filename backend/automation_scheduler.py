"""
AUTOMATION SCHEDULER
====================
APScheduler for batch automated notifications
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from automation_config import config
from automation_orchestrator import AutomationOrchestrator
from automation_database import get_session, AutomationSettings
from datetime import datetime
import traceback


class AutomationScheduler:
    """Background scheduler for automated batch notifications"""
    
    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.orchestrator = AutomationOrchestrator()
        self.is_running = False
    
    def start(self):
        """Start the scheduler"""
        if not config.SCHEDULER_ENABLED:
            print("⚠ Scheduler disabled in config")
            return
        
        if self.is_running:
            print("⚠ Scheduler already running")
            return
        
        try:
            # Add batch notification job
            self.scheduler.add_job(
                func=self._batch_notification_job,
                trigger=CronTrigger(
                    hour=config.BATCH_SCHEDULE_HOUR,
                    minute=config.BATCH_SCHEDULE_MINUTE
                ),
                id='daily_batch_notifications',
                name='Daily Batch Parent Notifications',
                replace_existing=True
            )
            
            self.scheduler.start()
            self.is_running = True
            print(f"✓ Automation scheduler started")
            print(f"  Daily batch: {config.BATCH_SCHEDULE_HOUR:02d}:{config.BATCH_SCHEDULE_MINUTE:02d}")
            
        except Exception as e:
            print(f"⚠ Scheduler start error: {e}")
            traceback.print_exc()
    
    def stop(self):
        """Stop the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            self.is_running = False
            print("✓ Automation scheduler stopped")
    
    def _batch_notification_job(self):
        """
        Batch notification job that runs on schedule.
        Processes all enabled classes and sends notifications.
        """
        print(f"\n{'='*60}")
        print(f"BATCH NOTIFICATION JOB - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        try:
            session = get_session()
            
            # Get all automation settings where batch is enabled
            settings_list = session.query(AutomationSettings).filter_by(batch_enabled=True).all()
            
            if not settings_list:
                print("No classes with batch automation enabled")
                return
            
            total_sent = 0
            
            for settings in settings_list:
                class_name = settings.class_name or "Global"
                print(f"\nProcessing: {class_name}")
                
                # Here you would typically:
                # 1. Fetch all students in this class
                # 2. Get their latest predictions
                # 3. Call orchestrator.batch_notify_class()
                
                # For now, we'll just log that it would run
                print(f"  - Would process students in {class_name}")
                print(f"  - Email: {settings.email_enabled}, SMS: {settings.sms_enabled}, Voice: {settings.voice_enabled}")
            
            print(f"\nBatch job completed. Total notifications: {total_sent}")
            
        except Exception as e:
            print(f"⚠ Batch job error: {e}")
            traceback.print_exc()
        
        finally:
            print(f"{'='*60}\n")
    
    def run_manual_batch(self, class_id: str = None):
        """Manually trigger batch notification (for testing)"""
        print(f"Running manual batch notification for class: {class_id or 'All'}")
        self._batch_notification_job()
    
    def get_status(self):
        """Get scheduler status"""
        jobs = []
        if self.scheduler.running:
            for job in self.scheduler.get_jobs():
                jobs.append({
                    'id': job.id,
                    'name': job.name,
                    'next_run': job.next_run_time.isoformat() if job.next_run_time else None,
                    'trigger': str(job.trigger)
                })
        
        return {
            'running': self.is_running,
            'scheduler_state': self.scheduler.state if hasattr(self.scheduler, 'state') else 'unknown',
            'jobs': jobs,
            'enabled': config.SCHEDULER_ENABLED
        }


# Singleton instance
automation_scheduler = AutomationScheduler()
