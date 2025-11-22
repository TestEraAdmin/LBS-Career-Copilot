/**
 * create_job_alert Tool
 *
 * Set up automated job notifications
 */

import { getDataStore } from '../data/data-store.js';
import { validateJobAlertCriteria } from '../utils/validators.js';
import { filterJobs } from '../utils/filters.js';
import type { JobAlert } from '../data/data-store.js';
import { randomUUID } from 'crypto';

export interface CreateJobAlertInput {
  student_id: string;
  alert_name: string;
  criteria: {
    keywords?: string[];
    industries?: string[];
    job_types?: string[];
    locations?: string[];
    salary_min?: number;
  };
  frequency: 'immediate' | 'daily' | 'weekly';
}

export async function createJobAlert(input: CreateJobAlertInput): Promise<any> {
  const dataStore = getDataStore();

  // Validate criteria
  const validation = validateJobAlertCriteria(input.criteria);
  if (!validation.valid) {
    return {
      success: false,
      error: validation.error,
    };
  }

  // Estimate number of current matches
  const allJobs = dataStore.getAllJobs();
  const matchingJobs = filterJobs(allJobs, {
    keywords: input.criteria.keywords,
    job_types: input.criteria.job_types,
    locations: input.criteria.locations,
    salary_min: input.criteria.salary_min,
  });

  // Create job alert
  const alertId = `alert-${randomUUID()}`;
  const alert: JobAlert = {
    alert_id: alertId,
    student_id: input.student_id,
    alert_name: input.alert_name,
    keywords: input.criteria.keywords || [],
    industries: input.criteria.industries || [],
    job_types: input.criteria.job_types || [],
    locations: input.criteria.locations || [],
    salary_min: input.criteria.salary_min || null,
    is_active: true,
    frequency: input.frequency,
    created_date: new Date().toISOString(),
  };

  dataStore.createJobAlert(alert);

  // Generate example matches
  const exampleMatches = matchingJobs.slice(0, 3).map(job => {
    const employer = dataStore.getEmployerById(job.employer_id);
    return `${job.job_title} at ${employer?.company_name} (${job.location})`;
  });

  return {
    success: true,
    alert_id: alertId,
    message: `Job alert "${input.alert_name}" created successfully!`,
    alert_details: {
      alert_name: input.alert_name,
      frequency: input.frequency,
      criteria: input.criteria,
      is_active: true,
      created_date: alert.created_date,
    },
    estimated_matches: matchingJobs.length,
    example_matches: exampleMatches,
    notification_info: {
      immediate: 'You will be notified immediately when new matching jobs are posted',
      daily: 'You will receive a daily digest of new matching jobs',
      weekly: 'You will receive a weekly summary of new matching jobs',
    }[input.frequency],
    suggested_next_actions: [
      matchingJobs.length === 0
        ? 'No current matches - consider broadening criteria'
        : `${matchingJobs.length} jobs currently match your criteria`,
      'You can modify alert criteria later if needed',
      'Check your notifications regularly',
      'View all your alerts with get_my_alerts (future feature)',
    ],
  };
}

export const createJobAlertToolDefinition = {
  name: 'create_job_alert',
  description: 'Set up automated job notifications based on search criteria. You will be notified when new jobs matching your criteria are posted.',
  inputSchema: {
    type: 'object',
    properties: {
      student_id: {
        type: 'string',
        description: "Student's unique identifier",
      },
      alert_name: {
        type: 'string',
        description: 'Name for this alert (e.g., "Tech PM roles in SF")',
      },
      criteria: {
        type: 'object',
        properties: {
          keywords: {
            type: 'array',
            items: { type: 'string' },
            description: 'Keywords to match in job title/description',
          },
          industries: {
            type: 'array',
            items: { type: 'string' },
            description: 'Industries to include',
          },
          job_types: {
            type: 'array',
            items: { type: 'string' },
            description: 'Job types: full-time, part-time, internship, co-op',
          },
          locations: {
            type: 'array',
            items: { type: 'string' },
            description: 'Locations to include',
          },
          salary_min: {
            type: 'number',
            description: 'Minimum salary requirement',
          },
        },
        description: 'Search criteria for the alert (at least one criterion required)',
      },
      frequency: {
        type: 'string',
        enum: ['immediate', 'daily', 'weekly'],
        description: 'How often you want to be notified',
      },
    },
    required: ['student_id', 'alert_name', 'criteria', 'frequency'],
  },
};
