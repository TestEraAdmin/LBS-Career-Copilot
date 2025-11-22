/**
 * get_my_saved_jobs Tool
 *
 * Get student's saved/bookmarked jobs
 */

import { getDataStore } from '../data/data-store.js';

export interface GetMySavedJobsInput {
  student_id: string;
}

export async function getMySavedJobs(input: GetMySavedJobsInput): Promise<any> {
  const dataStore = getDataStore();

  // Get saved jobs
  const savedJobs = dataStore.getSavedJobsByStudent(input.student_id);

  // Sort by saved date (most recent first)
  savedJobs.sort((a, b) =>
    new Date(b.saved_date).getTime() - new Date(a.saved_date).getTime()
  );

  // Enrich with job and employer data
  const results = savedJobs.map(saved => {
    const job = dataStore.getJobById(saved.job_id);
    const employer = job ? dataStore.getEmployerById(job.employer_id) : null;

    if (!job) {
      return null; // Job no longer exists
    }

    const deadline = new Date(job.application_deadline);
    const daysUntilDeadline = Math.floor(
      (deadline.getTime() - Date.now()) / (1000 * 60 * 60 * 24)
    );

    // Check if already applied
    const applications = dataStore.getApplicationsByStudent(input.student_id);
    const alreadyApplied = applications.some(app => app.job_id === job.job_id);

    return {
      saved_job_id: saved.saved_job_id,
      job_id: saved.job_id,
      job_title: job.job_title,
      company_name: employer?.company_name || 'Unknown Company',
      location: job.location,
      job_type: job.job_type,
      saved_date: saved.saved_date,
      notes: saved.notes,
      reminder_date: saved.reminder_date,
      application_deadline: job.application_deadline,
      days_until_deadline: daysUntilDeadline,
      deadline_urgency: daysUntilDeadline <= 3 ? 'urgent' : daysUntilDeadline <= 7 ? 'soon' : 'normal',
      is_active: job.is_active,
      already_applied: alreadyApplied,
    };
  }).filter(Boolean); // Remove null entries

  // Generate insights (results is already filtered to remove nulls)
  const urgentJobs = results.filter(r => r && r.deadline_urgency === 'urgent' && !r.already_applied);
  const soonJobs = results.filter(r => r && r.deadline_urgency === 'soon' && !r.already_applied);
  const expiredJobs = results.filter(r => r && r.days_until_deadline < 0);

  const suggestedNextActions = [];

  if (urgentJobs.length > 0) {
    suggestedNextActions.push(`⚠️ URGENT: ${urgentJobs.length} saved job(s) with deadline in 3 days or less!`);
    urgentJobs.forEach(job => {
      if (job) {
        suggestedNextActions.push(`  → ${job.job_title} at ${job.company_name} (${job.days_until_deadline} days left)`);
      }
    });
  }

  if (soonJobs.length > 0) {
    suggestedNextActions.push(`⏰ ${soonJobs.length} saved job(s) with deadline in next week`);
  }

  if (expiredJobs.length > 0) {
    suggestedNextActions.push(`${expiredJobs.length} saved job(s) have passed deadline - consider removing`);
  }

  if (results.length === 0) {
    suggestedNextActions.push('No saved jobs yet. Search for jobs and save interesting ones!');
  } else {
    suggestedNextActions.push('Review job details: use get_job_details tool');
    suggestedNextActions.push('Apply to jobs: use apply_to_job tool');
    suggestedNextActions.push('Prepare application materials: use lookup_resources tool');
  }

  return {
    success: true,
    saved_jobs: results,
    statistics: {
      total_saved: results.length,
      urgent_deadlines: urgentJobs.length,
      upcoming_deadlines: soonJobs.length,
      expired: expiredJobs.length,
      already_applied: results.filter(r => r && r.already_applied).length,
    },
    suggested_next_actions: suggestedNextActions,
  };
}

export const getMySavedJobsToolDefinition = {
  name: 'get_my_saved_jobs',
  description: "Get student's bookmarked jobs with deadline tracking and urgency indicators.",
  inputSchema: {
    type: 'object',
    properties: {
      student_id: {
        type: 'string',
        description: "Student's unique identifier",
      },
    },
    required: ['student_id'],
  },
};
