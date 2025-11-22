/**
 * get_job_details Tool
 *
 * Get detailed information about a specific job
 */

import { getDataStore } from '../data/data-store.js';

export interface GetJobDetailsInput {
  job_id: string;
  student_id?: string;
}

export async function getJobDetails(input: GetJobDetailsInput): Promise<any> {
  const dataStore = getDataStore();

  // Get job
  const job = dataStore.getJobById(input.job_id);
  if (!job) {
    return {
      success: false,
      error: `Job with ID ${input.job_id} not found.`,
    };
  }

  // Get employer
  const employer = dataStore.getEmployerById(job.employer_id);

  // Calculate deadline info
  const deadline = new Date(job.application_deadline);
  const daysUntilDeadline = Math.floor(
    (deadline.getTime() - Date.now()) / (1000 * 60 * 60 * 24)
  );

  // Check if student already applied
  let alreadyApplied = false;
  let applicationStatus = null;
  if (input.student_id) {
    const applications = dataStore.getApplicationsByStudent(input.student_id);
    const existingApp = applications.find(app => app.job_id === input.job_id);
    if (existingApp) {
      alreadyApplied = true;
      applicationStatus = existingApp.status;
    }
  }

  // Find similar jobs (same employer or same job type)
  const allJobs = dataStore.getAllJobs();
  const similarJobs = allJobs
    .filter(j =>
      j.job_id !== job.job_id &&
      j.is_active &&
      (j.employer_id === job.employer_id || j.job_type === job.job_type)
    )
    .slice(0, 3)
    .map(j => ({
      job_id: j.job_id,
      job_title: j.job_title,
      company_name: dataStore.getEmployerById(j.employer_id)?.company_name,
      location: j.location,
      job_type: j.job_type,
    }));

  // Related resources (mock - in real system would fetch from resource lookup)
  const relatedResources: string[] = [];

  // Add relevant resources based on job type/industry
  if (job.job_title.toLowerCase().includes('consult')) {
    relatedResources.push('res-001 - MBB Case Interview Guide');
    relatedResources.push('res-002 - Consulting Resume Template');
    relatedResources.push('res-004 - Consulting Networking Guide');
  } else if (job.job_title.toLowerCase().includes('banking') || job.job_title.toLowerCase().includes('analyst')) {
    relatedResources.push('res-008 - Investment Banking Resume Template');
    relatedResources.push('res-009 - Investment Banking Technical Interview Guide');
    relatedResources.push('res-010 - IB Behavioral Interview Questions');
  } else if (job.job_title.toLowerCase().includes('software') || job.job_title.toLowerCase().includes('engineer')) {
    relatedResources.push('res-012 - Software Engineering Resume for FAANG');
    relatedResources.push('res-013 - LeetCode Patterns and Problem-Solving Guide');
    relatedResources.push('res-014 - System Design Interview Preparation');
  } else if (job.job_title.toLowerCase().includes('product')) {
    relatedResources.push('res-017 - Product Management Resume Template');
    relatedResources.push('res-018 - Product Sense Interview Guide');
    relatedResources.push('res-019 - PM Analytical/Metrics Interview Guide');
  }

  // Add general resources
  if (relatedResources.length < 3) {
    relatedResources.push('res-023 - General Cover Letter Writing Guide');
    relatedResources.push('res-029 - Virtual Interview Best Practices');
  }

  return {
    success: true,
    job: {
      job_id: job.job_id,
      job_title: job.job_title,
      job_type: job.job_type,
      location: job.location,
      location_type: job.location_type,
      experience_level: job.experience_level,
      description: job.description,
      requirements: job.requirements,
      preferred_skills: job.preferred_skills,
      required_majors: job.required_majors,
      required_grad_years: job.required_grad_years,
      salary_range: job.salary_range_min && job.salary_range_max
        ? {
            min: job.salary_range_min,
            max: job.salary_range_max,
            currency: job.currency,
            display: `${job.currency} ${job.salary_range_min.toLocaleString()} - ${job.salary_range_max.toLocaleString()}`,
          }
        : null,
      num_openings: job.num_openings,
      application_deadline: job.application_deadline,
      days_until_deadline: daysUntilDeadline,
      deadline_urgency: daysUntilDeadline <= 7 ? 'urgent' : daysUntilDeadline <= 14 ? 'soon' : 'normal',
      posted_date: job.posted_date,
      application_url: job.application_url,
    },
    employer: employer ? {
      employer_id: employer.employer_id,
      company_name: employer.company_name,
      industry: employer.industry,
      company_size: employer.company_size,
      headquarters: employer.headquarters,
      description: employer.description,
      website: employer.website,
      is_actively_hiring: employer.is_actively_hiring,
    } : null,
    student_context: input.student_id ? {
      already_applied: alreadyApplied,
      application_status: applicationStatus,
    } : null,
    similar_jobs: similarJobs,
    related_resources: relatedResources,
    suggested_next_actions: alreadyApplied
      ? [
          `Your application status: ${applicationStatus}`,
          'View similar jobs',
          'Prepare for interviews with related resources',
        ]
      : [
          'Apply to this job: use apply_to_job tool',
          'Save for later: use save_job tool',
          'Research the company: use search_employers tool',
          'Find related events: use search_events tool',
          'Review prep materials from related_resources',
        ],
  };
}

export const getJobDetailsToolDefinition = {
  name: 'get_job_details',
  description: 'Get detailed information about a specific job posting, including full description, requirements, employer info, and related resources.',
  inputSchema: {
    type: 'object',
    properties: {
      job_id: {
        type: 'string',
        description: 'The unique identifier for the job',
      },
      student_id: {
        type: 'string',
        description: 'Student ID to check application status (optional)',
      },
    },
    required: ['job_id'],
  },
};
