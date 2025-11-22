/**
 * In-Memory Data Store for Mock Portal Data
 *
 * Manages mock jobs, employers, events, students, applications, saved jobs, and alerts
 */

import { readFileSync } from 'fs';
import { join } from 'path';

// Type definitions
export interface Job {
  job_id: string;
  employer_id: string;
  job_title: string;
  job_type: 'full-time' | 'part-time' | 'internship' | 'co-op' | 'contract';
  location: string;
  location_type: 'on-site' | 'hybrid' | 'remote';
  salary_range_min: number | null;
  salary_range_max: number | null;
  currency: string;
  description: string;
  requirements: string;
  preferred_skills: string[];
  required_majors: string[];
  required_grad_years: number[];
  application_deadline: string;
  posted_date: string;
  num_openings: number;
  experience_level: 'entry-level' | 'mid-level' | 'senior';
  is_active: boolean;
  application_url: string;
}

export interface Employer {
  employer_id: string;
  company_name: string;
  industry: string;
  company_size: 'startup' | 'small' | 'medium' | 'large' | 'enterprise';
  headquarters: string;
  description: string;
  website: string;
  logo_url: string;
  is_actively_hiring: boolean;
  preferred_majors: string[];
  recruitment_status: 'open' | 'invite-only' | 'closed';
}

export interface Event {
  event_id: string;
  employer_id: string | null;
  event_type: 'career-fair' | 'info-session' | 'workshop' | 'networking' | 'interview-day' | 'panel';
  event_name: string;
  description: string;
  event_date: string;
  event_end_date: string | null;
  location: string;
  location_type: 'in-person' | 'virtual' | 'hybrid';
  registration_deadline: string;
  max_attendees: number | null;
  current_registrations: number;
  target_audience: string[];
  required_preparation: string | null;
  dress_code: string | null;
  event_url: string;
  is_registration_open: boolean;
}

export interface StudentProfile {
  student_id: string;
  first_name: string;
  last_name: string;
  email: string;
  major: string;
  minor: string | null;
  expected_grad_year: number;
  gpa: number | null;
  skills: string[];
  interests: string[];
  target_industries: string[];
  target_job_functions: string[];
  preferred_locations: string[];
  work_authorization: string;
  resume_url: string | null;
  linkedin_url: string | null;
}

export interface Application {
  application_id: string;
  student_id: string;
  job_id: string;
  application_date: string;
  status: 'draft' | 'submitted' | 'under-review' | 'interview' | 'offer' | 'rejected' | 'withdrawn';
  cover_letter: string | null;
  resume_version: string;
  notes: string | null;
  last_updated: string;
}

export interface SavedJob {
  saved_job_id: string;
  student_id: string;
  job_id: string;
  saved_date: string;
  notes: string | null;
  reminder_date: string | null;
}

export interface JobAlert {
  alert_id: string;
  student_id: string;
  alert_name: string;
  keywords: string[];
  industries: string[];
  job_types: string[];
  locations: string[];
  salary_min: number | null;
  is_active: boolean;
  frequency: 'immediate' | 'daily' | 'weekly';
  created_date: string;
}

export interface EventRegistration {
  registration_id: string;
  student_id: string;
  event_id: string;
  registration_date: string;
  notes: string | null;
}

/**
 * DataStore class - manages all mock data
 */
export class DataStore {
  private jobs: Map<string, Job>;
  private employers: Map<string, Employer>;
  private events: Map<string, Event>;
  private students: Map<string, StudentProfile>;
  private applications: Map<string, Application>;
  private savedJobs: Map<string, SavedJob>;
  private jobAlerts: Map<string, JobAlert>;
  private eventRegistrations: Map<string, EventRegistration>;

  constructor(dataDir: string = '/Users/varun/Desktop/LBS Careers Agent/mcp-server/src/data') {
    this.jobs = new Map();
    this.employers = new Map();
    this.events = new Map();
    this.students = new Map();
    this.applications = new Map();
    this.savedJobs = new Map();
    this.jobAlerts = new Map();
    this.eventRegistrations = new Map();

    this.loadMockData(dataDir);
  }

  /**
   * Load mock data from JSON files
   */
  private loadMockData(dataDir: string): void {
    try {
      // Load jobs
      const jobsData: Job[] = JSON.parse(
        readFileSync(join(dataDir, 'mock-jobs.json'), 'utf-8')
      );
      jobsData.forEach(job => this.jobs.set(job.job_id, job));

      // Load employers
      const employersData: Employer[] = JSON.parse(
        readFileSync(join(dataDir, 'mock-employers.json'), 'utf-8')
      );
      employersData.forEach(emp => this.employers.set(emp.employer_id, emp));

      // Load events
      const eventsData: Event[] = JSON.parse(
        readFileSync(join(dataDir, 'mock-events.json'), 'utf-8')
      );
      eventsData.forEach(evt => this.events.set(evt.event_id, evt));

      // Load students
      const studentsData: StudentProfile[] = JSON.parse(
        readFileSync(join(dataDir, 'mock-students.json'), 'utf-8')
      );
      studentsData.forEach(student => this.students.set(student.student_id, student));

      console.error(`✅ Loaded mock data: ${this.jobs.size} jobs, ${this.employers.size} employers, ${this.events.size} events, ${this.students.size} students`);
    } catch (error) {
      console.error('Error loading mock data:', error);
    }
  }

  // ===== Job Operations =====

  getAllJobs(): Job[] {
    return Array.from(this.jobs.values());
  }

  getJobById(jobId: string): Job | undefined {
    return this.jobs.get(jobId);
  }

  // ===== Employer Operations =====

  getAllEmployers(): Employer[] {
    return Array.from(this.employers.values());
  }

  getEmployerById(employerId: string): Employer | undefined {
    return this.employers.get(employerId);
  }

  // ===== Event Operations =====

  getAllEvents(): Event[] {
    return Array.from(this.events.values());
  }

  getEventById(eventId: string): Event | undefined {
    return this.events.get(eventId);
  }

  // ===== Student Operations =====

  getStudentById(studentId: string): StudentProfile | undefined {
    return this.students.get(studentId);
  }

  // ===== Application Operations =====

  createApplication(application: Application): void {
    this.applications.set(application.application_id, application);
  }

  getApplicationsByStudent(studentId: string): Application[] {
    return Array.from(this.applications.values()).filter(
      app => app.student_id === studentId
    );
  }

  getApplicationById(applicationId: string): Application | undefined {
    return this.applications.get(applicationId);
  }

  updateApplicationStatus(applicationId: string, status: Application['status']): boolean {
    const app = this.applications.get(applicationId);
    if (!app) return false;

    app.status = status;
    app.last_updated = new Date().toISOString();
    return true;
  }

  // ===== Saved Jobs Operations =====

  saveJob(savedJob: SavedJob): void {
    this.savedJobs.set(savedJob.saved_job_id, savedJob);
  }

  getSavedJobsByStudent(studentId: string): SavedJob[] {
    return Array.from(this.savedJobs.values()).filter(
      saved => saved.student_id === studentId
    );
  }

  // ===== Job Alerts Operations =====

  createJobAlert(alert: JobAlert): void {
    this.jobAlerts.set(alert.alert_id, alert);
  }

  getAlertsByStudent(studentId: string): JobAlert[] {
    return Array.from(this.jobAlerts.values()).filter(
      alert => alert.student_id === studentId
    );
  }

  updateAlert(alertId: string, updates: Partial<JobAlert>): boolean {
    const alert = this.jobAlerts.get(alertId);
    if (!alert) return false;

    Object.assign(alert, updates);
    return true;
  }

  deleteAlert(alertId: string): boolean {
    return this.jobAlerts.delete(alertId);
  }

  // ===== Event Registration Operations =====

  registerForEvent(registration: EventRegistration): void {
    this.eventRegistrations.set(registration.registration_id, registration);

    // Increment current registrations count
    const event = this.events.get(registration.event_id);
    if (event) {
      event.current_registrations++;
    }
  }

  getEventRegistrationsByStudent(studentId: string): EventRegistration[] {
    return Array.from(this.eventRegistrations.values()).filter(
      reg => reg.student_id === studentId
    );
  }

  isStudentRegisteredForEvent(studentId: string, eventId: string): boolean {
    return Array.from(this.eventRegistrations.values()).some(
      reg => reg.student_id === studentId && reg.event_id === eventId
    );
  }
}

// Singleton instance
let dataStoreInstance: DataStore | null = null;

export function getDataStore(): DataStore {
  if (!dataStoreInstance) {
    dataStoreInstance = new DataStore();
  }
  return dataStoreInstance;
}
