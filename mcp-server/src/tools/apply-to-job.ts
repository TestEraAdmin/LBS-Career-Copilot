/**
 * apply_to_job Tool
 *
 * Submit a job application
 */

import { getDataStore } from '../data/data-store.js';
import { validateJobApplication, validateResumeVersion } from '../utils/validators.js';
import type { Application } from '../data/data-store.js';
import { randomUUID } from 'crypto';

export interface ApplyToJobInput {
  job_id: string;
  student_id: string;
  resume_version: string;
  cover_letter?: string;
  notes?: string;
}

export async function applyToJob(input: ApplyToJobInput): Promise<any> {
  const dataStore = getDataStore();

  // Get job
  const job = dataStore.getJobById(input.job_id);
  if (!job) {
    return {
      success: false,
      error: `Job with ID ${input.job_id} not found.`,
    };
  }

  // Get student profile
  const student = dataStore.getStudentById(input.student_id);
  if (!student) {
    return {
      success: false,
      error: 'Student profile not found.',
    };
  }

  // Get existing applications
  const existingApplications = dataStore.getApplicationsByStudent(input.student_id);

  // Validate application
  const validation = validateJobApplication(job, student, existingApplications);
  if (!validation.valid) {
    return {
      success: false,
      error: validation.error,
    };
  }

  // Validate resume version
  const resumeValidation = validateResumeVersion(input.resume_version);
  if (!resumeValidation.valid) {
    return {
      success: false,
      error: resumeValidation.error,
    };
  }

  // Create application
  const applicationId = `app-${randomUUID()}`;
  const application: Application = {
    application_id: applicationId,
    student_id: input.student_id,
    job_id: input.job_id,
    application_date: new Date().toISOString(),
    status: 'submitted',
    cover_letter: input.cover_letter || null,
    resume_version: input.resume_version,
    notes: input.notes || null,
    last_updated: new Date().toISOString(),
  };

  dataStore.createApplication(application);

  // Get employer info
  const employer = dataStore.getEmployerById(job.employer_id);

  // Generate next steps based on job type and company
  const nextSteps: string[] = [];

  if (job.job_title.toLowerCase().includes('consult')) {
    nextSteps.push('1. Prepare for case interviews - review frameworks and practice problems');
    nextSteps.push('2. Network with current consultants at the firm');
    nextSteps.push('3. Research recent firm projects and case studies');
    nextSteps.push('4. Typical timeline: 1-2 weeks for recruiter screening, then case interviews');
  } else if (job.job_title.toLowerCase().includes('software') || job.job_title.toLowerCase().includes('engineer')) {
    nextSteps.push('1. Practice coding problems on LeetCode (focus on Medium difficulty)');
    nextSteps.push('2. Review data structures and algorithms');
    nextSteps.push('3. Prepare behavioral stories using STAR method');
    nextSteps.push('4. Typical timeline: 1 week for recruiter call, then technical phone screen, then onsite');
  } else if (job.job_title.toLowerCase().includes('banking') || job.job_title.toLowerCase().includes('analyst')) {
    nextSteps.push('1. Master technical questions (valuation, accounting, M&A)');
    nextSteps.push('2. Prepare your story and "why investment banking" answer');
    nextSteps.push('3. Research recent deals the firm has worked on');
    nextSteps.push('4. Typical timeline: 1-2 weeks for first round, then Superday');
  } else if (job.job_title.toLowerCase().includes('product')) {
    nextSteps.push('1. Practice product design questions (design X for Y)');
    nextSteps.push('2. Prepare analytical/metrics case examples');
    nextSteps.push('3. Research the company\'s products and competitive landscape');
    nextSteps.push('4. Typical timeline: recruiter call, PM screen, then onsite with 4-5 interviews');
  } else {
    nextSteps.push('1. Research the company and role thoroughly');
    nextSteps.push('2. Prepare behavioral interview responses');
    nextSteps.push('3. Review your resume and be ready to discuss all experiences');
    nextSteps.push('4. Follow up with a thank you note after any interviews');
  }

  nextSteps.push('5. Track your application status regularly');
  nextSteps.push(`6. Application deadline: ${new Date(job.application_deadline).toLocaleDateString()} - mark your calendar`);

  // Suggested resources
  const suggestedResources: string[] = [];
  if (job.job_title.toLowerCase().includes('consult')) {
    suggestedResources.push('lookup_resources with career_function=consulting, resource_category=interview');
  } else if (job.job_title.toLowerCase().includes('software')) {
    suggestedResources.push('lookup_resources with career_function=technology, resource_category=interview');
  } else if (job.job_title.toLowerCase().includes('product')) {
    suggestedResources.push('lookup_resources with career_function=product-management, resource_category=interview');
  }

  return {
    success: true,
    application_id: applicationId,
    message: `Successfully submitted your application to ${job.job_title} at ${employer?.company_name || 'the company'}!`,
    application_details: {
      job_title: job.job_title,
      company_name: employer?.company_name,
      application_date: application.application_date,
      status: application.status,
      resume_used: input.resume_version,
      cover_letter_included: !!input.cover_letter,
    },
    next_steps: nextSteps,
    suggested_actions: [
      'Set a reminder to follow up in 1-2 weeks if you don\'t hear back',
      'Continue applying to other positions - don\'t put all eggs in one basket',
      'Start interview preparation now',
      'Look for related resources using lookup_resources tool',
      'Search for company events: use search_events tool',
    ],
    related_resources_search: suggestedResources,
  };
}

export const applyToJobToolDefinition = {
  name: 'apply_to_job',
  description: 'Submit a job application. IMPORTANT: This is a write operation that should only be executed after user confirmation, unless the user query is an explicit command to apply.',
  inputSchema: {
    type: 'object',
    properties: {
      job_id: {
        type: 'string',
        description: 'The unique identifier for the job',
      },
      student_id: {
        type: 'string',
        description: 'The student\'s unique identifier',
      },
      resume_version: {
        type: 'string',
        description: 'Version or name of the resume to use (e.g., "consulting_v2", "tech_resume")',
      },
      cover_letter: {
        type: 'string',
        description: 'Optional cover letter text',
      },
      notes: {
        type: 'string',
        description: 'Optional notes about the application',
      },
    },
    required: ['job_id', 'student_id', 'resume_version'],
  },
};
