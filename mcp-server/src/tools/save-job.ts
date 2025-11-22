/**
 * save_job Tool
 *
 * Bookmark a job for later
 */

import { getDataStore } from '../data/data-store.js';
import type { SavedJob } from '../data/data-store.js';
import { randomUUID } from 'crypto';

export interface SaveJobInput {
  job_id: string;
  student_id: string;
  notes?: string;
  set_reminder?: boolean;
  reminder_date?: string;
}

export async function saveJob(input: SaveJobInput): Promise<any> {
  const dataStore = getDataStore();

  // Get job to validate
  const job = dataStore.getJobById(input.job_id);
  if (!job) {
    return {
      success: false,
      error: `Job with ID ${input.job_id} not found.`,
    };
  }

  // Check if already saved
  const existingSavedJobs = dataStore.getSavedJobsByStudent(input.student_id);
  const alreadySaved = existingSavedJobs.some(saved => saved.job_id === input.job_id);

  if (alreadySaved) {
    return {
      success: false,
      error: 'You have already saved this job.',
    };
  }

  // Create saved job record
  const savedJobId = `saved-${randomUUID()}`;
  const savedJob: SavedJob = {
    saved_job_id: savedJobId,
    student_id: input.student_id,
    job_id: input.job_id,
    saved_date: new Date().toISOString(),
    notes: input.notes || null,
    reminder_date: input.reminder_date || null,
  };

  dataStore.saveJob(savedJob);

  // Get employer info
  const employer = dataStore.getEmployerById(job.employer_id);

  // Calculate deadline info
  const deadline = new Date(job.application_deadline);
  const daysUntilDeadline = Math.floor(
    (deadline.getTime() - Date.now()) / (1000 * 60 * 60 * 24)
  );

  return {
    success: true,
    saved_job_id: savedJobId,
    message: `Successfully saved ${job.job_title} at ${employer?.company_name}`,
    job_details: {
      job_title: job.job_title,
      company_name: employer?.company_name,
      location: job.location,
      job_type: job.job_type,
      application_deadline: job.application_deadline,
      days_until_deadline: daysUntilDeadline,
    },
    suggested_next_actions: [
      daysUntilDeadline <= 7
        ? `⚠️ Deadline in ${daysUntilDeadline} days - apply soon!`
        : 'Review this job regularly and apply when ready',
      'Get job details: use get_job_details tool',
      'Prepare application materials: use lookup_resources for resume/cover letter help',
      'Research the company: use search_employers tool',
      'View all saved jobs: use get_my_saved_jobs tool',
    ],
  };
}

export const saveJobToolDefinition = {
  name: 'save_job',
  description: 'Bookmark a job for later review. Useful for jobs you want to apply to but need more time to prepare.',
  inputSchema: {
    type: 'object',
    properties: {
      job_id: {
        type: 'string',
        description: 'The unique identifier for the job',
      },
      student_id: {
        type: 'string',
        description: "Student's unique identifier",
      },
      notes: {
        type: 'string',
        description: 'Optional notes about why you saved this job or what to prepare',
      },
      set_reminder: {
        type: 'boolean',
        description: 'Whether to set a reminder (for future enhancement)',
      },
      reminder_date: {
        type: 'string',
        description: 'Optional reminder date (ISO format)',
      },
    },
    required: ['job_id', 'student_id'],
  },
};
