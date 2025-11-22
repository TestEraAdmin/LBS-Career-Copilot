/**
 * search_employers Tool
 *
 * Search for companies on the portal
 */

import { getDataStore } from '../data/data-store.js';
import { filterEmployers } from '../utils/filters.js';
import type { EmployerSearchFilters } from '../utils/filters.js';

export interface SearchEmployersInput {
  keywords?: string[];
  industries?: string[];
  company_size?: string[];
  is_actively_hiring?: boolean;
  limit?: number;
}

export async function searchEmployers(input: SearchEmployersInput): Promise<any> {
  const dataStore = getDataStore();
  const limit = input.limit || 20;

  // Get all employers
  const allEmployers = dataStore.getAllEmployers();

  // Apply filters
  const filters: EmployerSearchFilters = {
    keywords: input.keywords,
    industries: input.industries,
    company_size: input.company_size,
    is_actively_hiring: input.is_actively_hiring,
  };

  const filteredEmployers = filterEmployers(allEmployers, filters);

  // Get job counts for each employer
  const allJobs = dataStore.getAllJobs();
  const results = filteredEmployers.slice(0, limit).map(employer => {
    const jobCount = allJobs.filter(
      job => job.employer_id === employer.employer_id && job.is_active
    ).length;

    return {
      employer_id: employer.employer_id,
      company_name: employer.company_name,
      industry: employer.industry,
      company_size: employer.company_size,
      headquarters: employer.headquarters,
      description: employer.description.substring(0, 200) + '...',
      website: employer.website,
      is_actively_hiring: employer.is_actively_hiring,
      recruitment_status: employer.recruitment_status,
      active_job_postings: jobCount,
    };
  });

  return {
    success: true,
    results,
    metadata: {
      total_count: filteredEmployers.length,
      showing_count: results.length,
      filters_applied: filters,
    },
    suggested_next_actions: [
      'View jobs from specific employers: use search_jobs with keywords',
      'Find company events: use search_events with employer filter',
      'Research companies before networking or applying',
    ],
  };
}

export const searchEmployersToolDefinition = {
  name: 'search_employers',
  description: 'Search for companies on the portal. Returns company information and current job posting counts.',
  inputSchema: {
    type: 'object',
    properties: {
      keywords: {
        type: 'array',
        items: { type: 'string' },
        description: 'Keywords to search in company name and description',
      },
      industries: {
        type: 'array',
        items: { type: 'string' },
        description: 'Industries to filter by (e.g., ["Technology", "Consulting"])',
      },
      company_size: {
        type: 'array',
        items: { type: 'string' },
        description: 'Company sizes: startup, small, medium, large, enterprise',
      },
      is_actively_hiring: {
        type: 'boolean',
        description: 'Filter for companies actively hiring',
      },
      limit: {
        type: 'number',
        description: 'Maximum number of results to return (default: 20)',
      },
    },
  },
};
