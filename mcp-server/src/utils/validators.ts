/**
 * Validation utilities for MCP tool inputs
 */

import type { Job, Event, StudentProfile, Application } from '../data/data-store.js';

export interface ValidationResult {
  valid: boolean;
  error?: string;
}

/**
 * Validate job application
 */
export function validateJobApplication(
  job: Job,
  studentProfile: StudentProfile,
  existingApplications: Application[]
): ValidationResult {
  // Check if job is active
  if (!job.is_active) {
    return {
      valid: false,
      error: 'This job posting is no longer active.',
    };
  }

  // Check application deadline
  const deadline = new Date(job.application_deadline);
  if (deadline < new Date()) {
    return {
      valid: false,
      error: 'Application deadline has passed.',
    };
  }

  // Check if student already applied
  const alreadyApplied = existingApplications.some(
    app => app.job_id === job.job_id && app.status !== 'withdrawn'
  );
  if (alreadyApplied) {
    return {
      valid: false,
      error: 'You have already applied to this position.',
    };
  }

  // Check graduation year requirement
  if (!job.required_grad_years.includes(studentProfile.expected_grad_year)) {
    return {
      valid: false,
      error: `This position requires graduation year ${job.required_grad_years.join(' or ')}.`,
    };
  }

  return { valid: true };
}

/**
 * Validate event registration
 */
export function validateEventRegistration(
  event: Event,
  studentProfile: StudentProfile,
  isAlreadyRegistered: boolean
): ValidationResult {
  // Check if registration is open
  if (!event.is_registration_open) {
    return {
      valid: false,
      error: 'Registration for this event is closed.',
    };
  }

  // Check registration deadline
  const deadline = new Date(event.registration_deadline);
  if (deadline < new Date()) {
    return {
      valid: false,
      error: 'Registration deadline has passed.',
    };
  }

  // Check if already registered
  if (isAlreadyRegistered) {
    return {
      valid: false,
      error: 'You are already registered for this event.',
    };
  }

  // Check capacity
  if (event.max_attendees !== null && event.current_registrations >= event.max_attendees) {
    return {
      valid: false,
      error: 'This event has reached maximum capacity.',
    };
  }

  // Check target audience (basic validation)
  // In a real system, this would be more sophisticated
  if (event.target_audience.length > 0) {
    const audienceMatch = event.target_audience.some(audience =>
      studentProfile.major.toLowerCase().includes(audience.toLowerCase())
    );
    if (!audienceMatch && !event.target_audience.includes('All')) {
      // Don't block, just warn in real system
      // For demo, we'll allow it
    }
  }

  return { valid: true };
}

/**
 * Validate application withdrawal
 */
export function validateApplicationWithdrawal(
  application: Application
): ValidationResult {
  // Check if application can be withdrawn
  if (application.status === 'withdrawn') {
    return {
      valid: false,
      error: 'Application has already been withdrawn.',
    };
  }

  if (application.status === 'offer') {
    return {
      valid: false,
      error: 'Cannot withdraw an application with an offer. Please contact the employer directly.',
    };
  }

  return { valid: true };
}

/**
 * Validate job alert criteria
 */
export function validateJobAlertCriteria(criteria: {
  keywords?: string[];
  industries?: string[];
  job_types?: string[];
  locations?: string[];
}): ValidationResult {
  // At least one criterion must be specified
  const hasAnyCriteria =
    (criteria.keywords && criteria.keywords.length > 0) ||
    (criteria.industries && criteria.industries.length > 0) ||
    (criteria.job_types && criteria.job_types.length > 0) ||
    (criteria.locations && criteria.locations.length > 0);

  if (!hasAnyCriteria) {
    return {
      valid: false,
      error: 'At least one search criterion must be specified for the job alert.',
    };
  }

  return { valid: true };
}

/**
 * Validate resume version exists (mock implementation)
 */
export function validateResumeVersion(resumeVersion: string): ValidationResult {
  // In a real system, this would check if the resume file exists
  // For demo, we accept any non-empty string
  if (!resumeVersion || resumeVersion.trim() === '') {
    return {
      valid: false,
      error: 'Resume version is required.',
    };
  }

  return { valid: true };
}
