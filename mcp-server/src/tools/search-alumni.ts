/**
 * Search Alumni Tool
 *
 * Find alumni for mentorship, networking, informational interviews, and career advice
 */

import { readFileSync } from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

interface Alumni {
  alumni_id: string;
  first_name: string;
  last_name: string;
  email: string;
  graduation_year: number;
  degree: string;
  current_company: string;
  current_title: string;
  industry: string;
  job_function: string;
  location: string;
  career_path: string[];
  expertise: string[];
  willing_to_mentor: boolean;
  preferred_contact: string;
  linkedin_url: string;
  interests: string[];
}

interface SearchAlumniInput {
  current_company?: string;
  industry?: string;
  job_function?: string;
  location?: string;
  expertise?: string[];
  willing_to_mentor?: boolean;
  graduation_year_range?: {
    min?: number;
    max?: number;
  };
  limit?: number;
}

interface SearchAlumniResult {
  success: boolean;
  alumni?: Array<{
    alumni_id: string;
    name: string;
    email: string;
    graduation_year: number;
    current_company: string;
    current_title: string;
    industry: string;
    job_function: string;
    location: string;
    career_path: string[];
    expertise: string[];
    willing_to_mentor: boolean;
    preferred_contact: string;
    linkedin_url: string;
    interests: string[];
    match_score: number;
    match_reasons: string[];
  }>;
  total_results: number;
  message?: string;
}

/**
 * Load alumni data from JSON file
 */
function loadAlumni(): Alumni[] {
  const alumniPath = path.resolve(__dirname, '../data/mock-alumni.json');
  const data = readFileSync(alumniPath, 'utf-8');
  return JSON.parse(data);
}

/**
 * Calculate match score between search criteria and alumni
 */
function calculateMatchScore(alumni: Alumni, input: SearchAlumniInput): {
  score: number;
  reasons: string[];
} {
  let score = 0;
  const reasons: string[] = [];

  // Company match (exact match gets high score)
  if (input.current_company) {
    if (alumni.current_company.toLowerCase() === input.current_company.toLowerCase()) {
      score += 50;
      reasons.push(`Works at ${alumni.current_company}`);
    } else if (
      alumni.current_company.toLowerCase().includes(input.current_company.toLowerCase()) ||
      input.current_company.toLowerCase().includes(alumni.current_company.toLowerCase())
    ) {
      score += 30;
      reasons.push(`Works at ${alumni.current_company}`);
    }
  }

  // Industry match
  if (input.industry) {
    if (
      alumni.industry.toLowerCase().includes(input.industry.toLowerCase()) ||
      input.industry.toLowerCase().includes(alumni.industry.toLowerCase())
    ) {
      score += 40;
      reasons.push(`Works in ${alumni.industry}`);
    }
  }

  // Job function match
  if (input.job_function) {
    if (
      alumni.job_function.toLowerCase().includes(input.job_function.toLowerCase()) ||
      input.job_function.toLowerCase().includes(alumni.job_function.toLowerCase())
    ) {
      score += 35;
      reasons.push(`${alumni.job_function} experience`);
    }
  }

  // Expertise match
  if (input.expertise && input.expertise.length > 0) {
    const expertiseMatches = input.expertise.filter(exp =>
      alumni.expertise.some(ae =>
        ae.toLowerCase().includes(exp.toLowerCase()) ||
        exp.toLowerCase().includes(ae.toLowerCase())
      )
    );
    if (expertiseMatches.length > 0) {
      score += expertiseMatches.length * 20;
      reasons.push(`Expertise: ${expertiseMatches.join(', ')}`);
    }
  }

  // Location match
  if (input.location) {
    if (
      alumni.location.toLowerCase().includes(input.location.toLowerCase()) ||
      input.location.toLowerCase().includes(alumni.location.toLowerCase())
    ) {
      score += 15;
      reasons.push(`Based in ${alumni.location}`);
    }
  }

  // Mentorship preference
  if (input.willing_to_mentor !== undefined) {
    if (alumni.willing_to_mentor === input.willing_to_mentor) {
      if (input.willing_to_mentor) {
        score += 25;
        reasons.push('Open to mentoring');
      }
    } else if (input.willing_to_mentor && !alumni.willing_to_mentor) {
      // Penalize if specifically looking for mentors but alumni not willing
      score -= 10;
    }
  }

  // Graduation year range
  if (input.graduation_year_range) {
    const { min, max } = input.graduation_year_range;
    if (
      (!min || alumni.graduation_year >= min) &&
      (!max || alumni.graduation_year <= max)
    ) {
      score += 10;
      reasons.push(`Graduated ${alumni.graduation_year}`);
    }
  }

  return { score, reasons };
}

/**
 * Search alumni tool handler
 */
export async function searchAlumni(input: SearchAlumniInput): Promise<SearchAlumniResult> {
  try {
    const alumni = loadAlumni();
    const limit = input.limit || 10;

    // Calculate match scores for all alumni
    const scoredAlumni = alumni.map(alum => {
      const { score, reasons } = calculateMatchScore(alum, input);
      return {
        alumni: alum,
        score,
        reasons,
      };
    });

    // Filter to alumni with any match and sort by score
    const matchedAlumni = scoredAlumni
      .filter(a => a.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, limit);

    if (matchedAlumni.length === 0) {
      return {
        success: true,
        alumni: [],
        total_results: 0,
        message: 'No alumni found matching your criteria. Try broadening your search.',
      };
    }

    const results = matchedAlumni.map(({ alumni: alum, score, reasons }) => ({
      alumni_id: alum.alumni_id,
      name: `${alum.first_name} ${alum.last_name}`,
      email: alum.email,
      graduation_year: alum.graduation_year,
      current_company: alum.current_company,
      current_title: alum.current_title,
      industry: alum.industry,
      job_function: alum.job_function,
      location: alum.location,
      career_path: alum.career_path,
      expertise: alum.expertise,
      willing_to_mentor: alum.willing_to_mentor,
      preferred_contact: alum.preferred_contact,
      linkedin_url: alum.linkedin_url,
      interests: alum.interests,
      match_score: score,
      match_reasons: reasons,
    }));

    return {
      success: true,
      alumni: results,
      total_results: matchedAlumni.length,
      message: `Found ${matchedAlumni.length} alumni matching your criteria`,
    };
  } catch (error) {
    console.error('Error searching alumni:', error);
    return {
      success: false,
      alumni: [],
      total_results: 0,
      message: error instanceof Error ? error.message : 'Failed to search alumni',
    };
  }
}

/**
 * Tool definition for MCP
 */
export const searchAlumniTool = {
  name: 'search_alumni',
  description: `Search the alumni directory to find graduates for networking, mentorship, informational interviews, or career advice.

Use this when students ask to:
- Find alumni working at specific companies
- Connect with mentors in target industries
- Get informational interviews
- Learn about career paths
- Network with people in specific roles
- Get advice from recent graduates

Returns alumni profiles with contact information, career paths, and expertise.`,
  inputSchema: {
    type: 'object',
    properties: {
      current_company: {
        type: 'string',
        description: 'Filter by current company (e.g., "McKinsey", "Goldman Sachs", "Google")',
      },
      industry: {
        type: 'string',
        description: 'Filter by industry (e.g., "Management Consulting", "Investment Banking", "Technology")',
      },
      job_function: {
        type: 'string',
        description: 'Filter by job function (e.g., "Strategy consulting", "Product management", "Investment banking")',
      },
      location: {
        type: 'string',
        description: 'Filter by current location',
      },
      expertise: {
        type: 'array',
        items: { type: 'string' },
        description: 'Filter by areas of expertise (e.g., "Case interviews", "Product management interviews", "Networking")',
      },
      willing_to_mentor: {
        type: 'boolean',
        description: 'Filter to only alumni willing to mentor',
      },
      graduation_year_range: {
        type: 'object',
        properties: {
          min: {
            type: 'number',
            description: 'Minimum graduation year',
          },
          max: {
            type: 'number',
            description: 'Maximum graduation year',
          },
        },
        description: 'Filter by graduation year range (useful for finding recent grads)',
      },
      limit: {
        type: 'number',
        description: 'Maximum number of results to return (default: 10)',
        default: 10,
      },
    },
  },
};
