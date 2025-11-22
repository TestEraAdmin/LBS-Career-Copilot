/**
 * withdraw_application Tool
 *
 * Withdraw a submitted application
 */

import { getDataStore } from '../data/data-store.js';
import { validateApplicationWithdrawal } from '../utils/validators.js';

export interface WithdrawApplicationInput {
  application_id: string;
  student_id: string;
  reason?: string;
}

export async function withdrawApplication(input: WithdrawApplicationInput): Promise<any> {
  const dataStore = getDataStore();

  // Get application
  const application = dataStore.getApplicationById(input.application_id);
  if (!application) {
    return {
      success: false,
      error: `Application with ID ${input.application_id} not found.`,
    };
  }

  // Verify ownership
  if (application.student_id !== input.student_id) {
    return {
      success: false,
      error: 'You can only withdraw your own applications.',
    };
  }

  // Validate withdrawal
  const validation = validateApplicationWithdrawal(application);
  if (!validation.valid) {
    return {
      success: false,
      error: validation.error,
    };
  }

  // Get job and employer info
  const job = dataStore.getJobById(application.job_id);
  const employer = job ? dataStore.getEmployerById(job.employer_id) : null;

  // Update application status
  const success = dataStore.updateApplicationStatus(input.application_id, 'withdrawn');

  if (!success) {
    return {
      success: false,
      error: 'Failed to withdraw application.',
    };
  }

  return {
    success: true,
    message: `Application to ${job?.job_title || 'position'} at ${employer?.company_name || 'company'} has been withdrawn.`,
    application_details: {
      application_id: input.application_id,
      job_title: job?.job_title,
      company_name: employer?.company_name,
      application_date: application.application_date,
      previous_status: application.status,
      new_status: 'withdrawn',
      withdrawal_date: new Date().toISOString(),
    },
    important_notes: [
      '⚠️ This action cannot be undone',
      'The company will be notified of your withdrawal',
      'You can reapply to this position later if it is still open',
      'Consider your decision carefully before withdrawing',
    ],
    suggested_next_actions: [
      'If you withdrew due to another offer, congratulations!',
      'If you want to focus on other opportunities, continue your job search',
      'Search for similar positions: use search_jobs tool',
      'Keep track of remaining applications: use get_my_applications tool',
    ],
  };
}

export const withdrawApplicationToolDefinition = {
  name: 'withdraw_application',
  description: 'Withdraw a submitted job application. IMPORTANT: This is a sensitive write operation that should only be executed after explicit user confirmation and understanding that it cannot be undone.',
  inputSchema: {
    type: 'object',
    properties: {
      application_id: {
        type: 'string',
        description: 'The unique identifier for the application to withdraw',
      },
      student_id: {
        type: 'string',
        description: "Student's unique identifier (for verification)",
      },
      reason: {
        type: 'string',
        description: 'Optional reason for withdrawal',
      },
    },
    required: ['application_id', 'student_id'],
  },
};
