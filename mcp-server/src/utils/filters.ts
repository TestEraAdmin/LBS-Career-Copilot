/**
 * Filtering utilities for jobs, employers, and events
 */

import type { Job, Employer, Event } from '../data/data-store.js';

export interface JobSearchFilters {
  keywords?: string[];
  industries?: string[];
  job_types?: string[];
  locations?: string[];
  salary_min?: number;
  experience_level?: string;
  posted_within_days?: number;
}

/**
 * Filter jobs based on search criteria
 */
export function filterJobs(jobs: Job[], filters: JobSearchFilters): Job[] {
  let filtered = jobs.filter(job => job.is_active);

  // Keyword filter (search in title and description)
  if (filters.keywords && filters.keywords.length > 0) {
    filtered = filtered.filter(job => {
      const searchText = `${job.job_title} ${job.description} ${job.requirements}`.toLowerCase();
      return filters.keywords!.some(keyword =>
        searchText.includes(keyword.toLowerCase())
      );
    });
  }

  // Job type filter
  if (filters.job_types && filters.job_types.length > 0) {
    filtered = filtered.filter(job =>
      filters.job_types!.some(type => job.job_type === type)
    );
  }

  // Location filter
  if (filters.locations && filters.locations.length > 0) {
    filtered = filtered.filter(job =>
      filters.locations!.some(loc =>
        job.location.toLowerCase().includes(loc.toLowerCase())
      )
    );
  }

  // Salary minimum filter
  if (filters.salary_min !== undefined && filters.salary_min !== null) {
    filtered = filtered.filter(job => {
      if (job.salary_range_max === null) return true;
      return job.salary_range_max >= filters.salary_min!;
    });
  }

  // Experience level filter
  if (filters.experience_level) {
    filtered = filtered.filter(job =>
      job.experience_level === filters.experience_level
    );
  }

  // Posted within days filter
  if (filters.posted_within_days !== undefined) {
    const cutoffDate = new Date();
    cutoffDate.setDate(cutoffDate.getDate() - filters.posted_within_days);

    filtered = filtered.filter(job => {
      const postedDate = new Date(job.posted_date);
      return postedDate >= cutoffDate;
    });
  }

  return filtered;
}

export interface EmployerSearchFilters {
  keywords?: string[];
  industries?: string[];
  company_size?: string[];
  is_actively_hiring?: boolean;
}

/**
 * Filter employers based on search criteria
 */
export function filterEmployers(employers: Employer[], filters: EmployerSearchFilters): Employer[] {
  let filtered = [...employers];

  // Keyword filter
  if (filters.keywords && filters.keywords.length > 0) {
    filtered = filtered.filter(emp => {
      const searchText = `${emp.company_name} ${emp.description} ${emp.industry}`.toLowerCase();
      return filters.keywords!.some(keyword =>
        searchText.includes(keyword.toLowerCase())
      );
    });
  }

  // Industry filter
  if (filters.industries && filters.industries.length > 0) {
    filtered = filtered.filter(emp =>
      filters.industries!.some(ind =>
        emp.industry.toLowerCase().includes(ind.toLowerCase())
      )
    );
  }

  // Company size filter
  if (filters.company_size && filters.company_size.length > 0) {
    filtered = filtered.filter(emp =>
      filters.company_size!.includes(emp.company_size)
    );
  }

  // Actively hiring filter
  if (filters.is_actively_hiring !== undefined) {
    filtered = filtered.filter(emp =>
      emp.is_actively_hiring === filters.is_actively_hiring
    );
  }

  return filtered;
}

export interface EventSearchFilters {
  event_types?: string[];
  date_range?: { start: string; end: string };
  employers?: string[];
  is_registration_open?: boolean;
}

/**
 * Filter events based on search criteria
 */
export function filterEvents(events: Event[], filters: EventSearchFilters): Event[] {
  let filtered = [...events];

  // Event type filter
  if (filters.event_types && filters.event_types.length > 0) {
    filtered = filtered.filter(evt =>
      filters.event_types!.includes(evt.event_type)
    );
  }

  // Date range filter
  if (filters.date_range) {
    const startDate = new Date(filters.date_range.start);
    const endDate = new Date(filters.date_range.end);

    filtered = filtered.filter(evt => {
      const eventDate = new Date(evt.event_date);
      return eventDate >= startDate && eventDate <= endDate;
    });
  }

  // Employer filter
  if (filters.employers && filters.employers.length > 0) {
    filtered = filtered.filter(evt =>
      evt.employer_id && filters.employers!.includes(evt.employer_id)
    );
  }

  // Registration open filter
  if (filters.is_registration_open !== undefined) {
    filtered = filtered.filter(evt =>
      evt.is_registration_open === filters.is_registration_open
    );
  }

  return filtered;
}
