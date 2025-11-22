/**
 * search_events Tool
 *
 * Search for career events
 */

import { getDataStore } from '../data/data-store.js';
import { filterEvents } from '../utils/filters.js';
import type { EventSearchFilters } from '../utils/filters.js';

export interface SearchEventsInput {
  event_types?: string[];
  date_range?: { start: string; end: string };
  employers?: string[];
  is_registration_open?: boolean;
  limit?: number;
  student_id?: string;
}

export async function searchEvents(input: SearchEventsInput): Promise<any> {
  const dataStore = getDataStore();
  const limit = input.limit || 20;

  // Get all events
  const allEvents = dataStore.getAllEvents();

  // Apply filters
  const filters: EventSearchFilters = {
    event_types: input.event_types,
    date_range: input.date_range,
    employers: input.employers,
    is_registration_open: input.is_registration_open,
  };

  const filteredEvents = filterEvents(allEvents, filters);

  // Sort by event date (upcoming first)
  filteredEvents.sort((a, b) =>
    new Date(a.event_date).getTime() - new Date(b.event_date).getTime()
  );

  // Check registration status if student_id provided
  let registrations: Set<string> | undefined;
  if (input.student_id) {
    const studentRegs = dataStore.getEventRegistrationsByStudent(input.student_id);
    registrations = new Set(studentRegs.map(r => r.event_id));
  }

  // Format results
  const results = filteredEvents.slice(0, limit).map(event => {
    const employer = event.employer_id
      ? dataStore.getEmployerById(event.employer_id)
      : null;

    const eventDate = new Date(event.event_date);
    const daysUntilEvent = Math.floor(
      (eventDate.getTime() - Date.now()) / (1000 * 60 * 60 * 24)
    );

    const registrationDeadline = new Date(event.registration_deadline);
    const daysUntilDeadline = Math.floor(
      (registrationDeadline.getTime() - Date.now()) / (1000 * 60 * 60 * 24)
    );

    const spotsRemaining = event.max_attendees
      ? event.max_attendees - event.current_registrations
      : null;

    return {
      event_id: event.event_id,
      event_name: event.event_name,
      event_type: event.event_type,
      company_name: employer?.company_name || null,
      event_date: event.event_date,
      days_until_event: daysUntilEvent,
      location: event.location,
      location_type: event.location_type,
      description: event.description.substring(0, 200) + '...',
      is_registration_open: event.is_registration_open,
      registration_deadline: event.registration_deadline,
      days_until_deadline: daysUntilDeadline,
      capacity: event.max_attendees
        ? `${event.current_registrations}/${event.max_attendees}`
        : 'Unlimited',
      spots_remaining: spotsRemaining,
      already_registered: registrations?.has(event.event_id) || false,
      target_audience: event.target_audience,
      urgency: daysUntilDeadline <= 3 ? 'urgent' : daysUntilDeadline <= 7 ? 'soon' : 'normal',
    };
  });

  // Generate suggestions
  const suggestedNextActions = [];
  if (results.length > 0) {
    const urgentEvents = results.filter(e => e.urgency === 'urgent' && e.is_registration_open);
    if (urgentEvents.length > 0) {
      suggestedNextActions.push(`⚠️ ${urgentEvents.length} event(s) with registration closing in 3 days!`);
    }

    const unregistered = results.filter(e => !e.already_registered && e.is_registration_open);
    if (unregistered.length > 0) {
      suggestedNextActions.push('Register for events: use register_for_event tool');
    }

    suggestedNextActions.push('Prepare for events: use lookup_resources for networking guides');
  } else {
    suggestedNextActions.push('Try broadening search criteria (different event types or date range)');
    suggestedNextActions.push('Check upcoming events regularly');
  }

  return {
    success: true,
    results,
    metadata: {
      total_count: filteredEvents.length,
      showing_count: results.length,
      filters_applied: filters,
      student_checked: !!input.student_id,
    },
    suggested_next_actions: suggestedNextActions,
  };
}

export const searchEventsToolDefinition = {
  name: 'search_events',
  description: 'Search for career events including career fairs, info sessions, workshops, and networking events.',
  inputSchema: {
    type: 'object',
    properties: {
      event_types: {
        type: 'array',
        items: { type: 'string' },
        description: 'Event types: career-fair, info-session, workshop, networking, interview-day, panel',
      },
      date_range: {
        type: 'object',
        properties: {
          start: { type: 'string', description: 'Start date (ISO format)' },
          end: { type: 'string', description: 'End date (ISO format)' },
        },
        description: 'Date range to search within',
      },
      employers: {
        type: 'array',
        items: { type: 'string' },
        description: 'Filter by specific employer IDs',
      },
      is_registration_open: {
        type: 'boolean',
        description: 'Only show events with open registration',
      },
      limit: {
        type: 'number',
        description: 'Maximum number of results (default: 20)',
      },
      student_id: {
        type: 'string',
        description: 'Student ID to check registration status (optional)',
      },
    },
  },
};
