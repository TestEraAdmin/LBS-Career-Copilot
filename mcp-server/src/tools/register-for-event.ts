/**
 * register_for_event Tool
 *
 * Register for a career event
 */

import { getDataStore } from '../data/data-store.js';
import { validateEventRegistration } from '../utils/validators.js';
import type { EventRegistration } from '../data/data-store.js';
import { randomUUID } from 'crypto';

export interface RegisterForEventInput {
  event_id: string;
  student_id: string;
  notes?: string;
}

export async function registerForEvent(input: RegisterForEventInput): Promise<any> {
  const dataStore = getDataStore();

  // Get event
  const event = dataStore.getEventById(input.event_id);
  if (!event) {
    return {
      success: false,
      error: `Event with ID ${input.event_id} not found.`,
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

  // Check if already registered
  const isAlreadyRegistered = dataStore.isStudentRegisteredForEvent(
    input.student_id,
    input.event_id
  );

  // Validate registration
  const validation = validateEventRegistration(event, student, isAlreadyRegistered);
  if (!validation.valid) {
    return {
      success: false,
      error: validation.error,
    };
  }

  // Create registration
  const registrationId = `reg-${randomUUID()}`;
  const registration: EventRegistration = {
    registration_id: registrationId,
    student_id: input.student_id,
    event_id: input.event_id,
    registration_date: new Date().toISOString(),
    notes: input.notes || null,
  };

  dataStore.registerForEvent(registration);

  // Get employer info if applicable
  const employer = event.employer_id
    ? dataStore.getEmployerById(event.employer_id)
    : null;

  // Calculate event timing
  const eventDate = new Date(event.event_date);
  const daysUntilEvent = Math.floor(
    (eventDate.getTime() - Date.now()) / (1000 * 60 * 60 * 24)
  );

  // Generate preparation steps based on event type
  const preparationSteps: string[] = [];

  if (event.event_type === 'career-fair') {
    preparationSteps.push('1. Bring 10+ copies of your resume');
    preparationSteps.push('2. Prepare 30-second elevator pitch');
    preparationSteps.push('3. Research attending companies');
    preparationSteps.push('4. Dress professionally (business formal)');
    preparationSteps.push('5. Bring business cards if you have them');
  } else if (event.event_type === 'info-session') {
    preparationSteps.push('1. Research the company thoroughly');
    preparationSteps.push('2. Prepare 3-5 thoughtful questions');
    preparationSteps.push('3. Bring a copy of your resume');
    preparationSteps.push('4. Dress business casual');
    preparationSteps.push('5. Plan to arrive 10 minutes early for networking');
  } else if (event.event_type === 'networking') {
    preparationSteps.push('1. Perfect your elevator pitch');
    preparationSteps.push('2. Bring business cards and resumes');
    preparationSteps.push('3. Research attendees/speakers if known');
    preparationSteps.push('4. Prepare conversation starters');
    preparationSteps.push('5. Plan follow-up strategy (LinkedIn, email)');
  } else if (event.event_type === 'workshop') {
    preparationSteps.push('1. Review workshop materials if provided');
    preparationSteps.push('2. Bring notebook and pen');
    preparationSteps.push('3. Prepare questions on the topic');
    preparationSteps.push('4. Come ready to participate actively');
  } else if (event.event_type === 'interview-day') {
    preparationSteps.push('1. Review your application materials');
    preparationSteps.push('2. Practice common interview questions');
    preparationSteps.push('3. Research the company and role deeply');
    preparationSteps.push('4. Prepare questions for interviewers');
    preparationSteps.push('5. Plan to arrive 15 minutes early');
  }

  if (event.required_preparation) {
    preparationSteps.push(`⚠️ Required: ${event.required_preparation}`);
  }

  // Suggest related resources
  const relatedResources: string[] = [];
  if (event.event_type === 'career-fair' || event.event_type === 'networking') {
    relatedResources.push('res-024 - Networking Fundamentals for Introverts');
    relatedResources.push('res-027 - LinkedIn Profile Optimization');
    relatedResources.push('res-044 - Coffee Chat Conversation Guide');
  }
  if (event.event_type === 'info-session' && employer) {
    relatedResources.push('res-045 - Company Research Framework');
  }

  return {
    success: true,
    registration_id: registrationId,
    message: `Successfully registered for ${event.event_name}!`,
    event_details: {
      event_name: event.event_name,
      event_type: event.event_type,
      company_name: employer?.company_name || null,
      event_date: event.event_date,
      days_until_event: daysUntilEvent,
      location: event.location,
      location_type: event.location_type,
      dress_code: event.dress_code,
      event_url: event.event_url,
    },
    preparation_steps: preparationSteps,
    related_resources: relatedResources,
    suggested_next_actions: [
      `Add to calendar: ${eventDate.toLocaleDateString()} at ${eventDate.toLocaleTimeString()}`,
      daysUntilEvent <= 3
        ? '⚠️ Event is coming up soon - start preparing now!'
        : 'Start preparing early to make the most of this event',
      'Review preparation resources using lookup_resources tool',
      'Set reminder for 1-2 days before event',
    ],
  };
}

export const registerForEventToolDefinition = {
  name: 'register_for_event',
  description: 'Register for a career event. IMPORTANT: This is a write operation that should only be executed after user confirmation.',
  inputSchema: {
    type: 'object',
    properties: {
      event_id: {
        type: 'string',
        description: 'The unique identifier for the event',
      },
      student_id: {
        type: 'string',
        description: "Student's unique identifier",
      },
      notes: {
        type: 'string',
        description: 'Optional notes about why attending or goals for the event',
      },
    },
    required: ['event_id', 'student_id'],
  },
};
