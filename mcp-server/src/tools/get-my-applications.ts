/**
 * get_my_applications Tool
 *
 * Retrieve student's application history
 */

import { getDataStore } from '../data/data-store.js';

export interface GetMyApplicationsInput {
  student_id: string;
  status_filter?: string;
}

export async function getMyApplications(input: GetMyApplicationsInput): Promise<any> {
  const dataStore = getDataStore();

  // Get student applications
  let applications = dataStore.getApplicationsByStudent(input.student_id);

  // Apply status filter if provided
  if (input.status_filter) {
    applications = applications.filter(app => app.status === input.status_filter);
  }

  // Sort by application date (most recent first)
  applications.sort((a, b) =>
    new Date(b.application_date).getTime() - new Date(a.application_date).getTime()
  );

  // Enrich with job and employer data
  const results = applications.map(app => {
    const job = dataStore.getJobById(app.job_id);
    const employer = job ? dataStore.getEmployerById(job.employer_id) : null;

    return {
      application_id: app.application_id,
      job_id: app.job_id,
      job_title: job?.job_title || 'Unknown Position',
      company_name: employer?.company_name || 'Unknown Company',
      status: app.status,
      application_date: app.application_date,
      last_updated: app.last_updated,
      resume_version: app.resume_version,
      cover_letter_included: !!app.cover_letter,
      notes: app.notes,
      job_details: job ? {
        location: job.location,
        job_type: job.job_type,
        application_deadline: job.application_deadline,
      } : null,
    };
  });

  // Generate statistics
  const stats = {
    total_applications: results.length,
    by_status: {
      submitted: results.filter(r => r.status === 'submitted').length,
      under_review: results.filter(r => r.status === 'under-review').length,
      interview: results.filter(r => r.status === 'interview').length,
      offer: results.filter(r => r.status === 'offer').length,
      rejected: results.filter(r => r.status === 'rejected').length,
      withdrawn: results.filter(r => r.status === 'withdrawn').length,
    },
  };

  // Generate next steps
  const suggestedNextActions = [];
  if (stats.by_status.interview > 0) {
    suggestedNextActions.push(`You have ${stats.by_status.interview} interview(s) - prepare with lookup_resources`);
  }
  if (stats.by_status.offer > 0) {
    suggestedNextActions.push(`🎉 You have ${stats.by_status.offer} offer(s)! Review and negotiate if needed`);
  }
  if (stats.total_applications === 0) {
    suggestedNextActions.push('Start applying! Search for jobs with search_jobs');
  } else if (stats.total_applications < 5) {
    suggestedNextActions.push('Consider applying to more positions to increase your chances');
  }

  suggestedNextActions.push('Track application status and follow up after 1-2 weeks');
  suggestedNextActions.push('Continue networking and preparing for interviews');

  return {
    success: true,
    applications: results,
    statistics: stats,
    suggested_next_actions: suggestedNextActions,
  };
}

export const getMyApplicationsToolDefinition = {
  name: 'get_my_applications',
  description: "Retrieve student's application history with status tracking and statistics.",
  inputSchema: {
    type: 'object',
    properties: {
      student_id: {
        type: 'string',
        description: "Student's unique identifier",
      },
      status_filter: {
        type: 'string',
        description: 'Optional filter by status: submitted, under-review, interview, offer, rejected, withdrawn',
      },
    },
    required: ['student_id'],
  },
};
