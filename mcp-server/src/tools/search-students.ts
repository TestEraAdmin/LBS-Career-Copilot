/**
 * Search Students Tool
 *
 * Find current students for networking, study groups, or prep partners
 */

import { readFileSync } from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

interface Student {
  student_id: string;
  first_name: string;
  last_name: string;
  email: string;
  major: string;
  minor: string | null;
  expected_grad_year: number;
  gpa: number;
  skills: string[];
  interests: string[];
  target_industries: string[];
  target_job_functions: string[];
  preferred_locations: string[];
  work_authorization: string;
  resume_url: string;
  linkedin_url: string;
}

interface SearchStudentsInput {
  target_industries?: string[];
  target_functions?: string[];
  skills?: string[];
  interests?: string[];
  graduation_year?: number;
  location?: string;
  limit?: number;
}

interface SearchStudentsResult {
  success: boolean;
  students?: Array<{
    student_id: string;
    name: string;
    email: string;
    graduation_year: number;
    target_industries: string[];
    target_functions: string[];
    interests: string[];
    skills: string[];
    preferred_locations: string[];
    linkedin_url: string;
    match_score: number;
    match_reasons: string[];
  }>;
  total_results: number;
  message?: string;
}

/**
 * Load student data from JSON file
 */
function loadStudents(): Student[] {
  const studentsPath = path.resolve(__dirname, '../data/mock-students.json');
  const data = readFileSync(studentsPath, 'utf-8');
  return JSON.parse(data);
}

/**
 * Calculate match score between search criteria and student
 */
function calculateMatchScore(student: Student, input: SearchStudentsInput): {
  score: number;
  reasons: string[];
} {
  let score = 0;
  const reasons: string[] = [];

  // Industry match (highest weight)
  if (input.target_industries && input.target_industries.length > 0) {
    const industryMatches = input.target_industries.filter(industry =>
      student.target_industries.some(si =>
        si.toLowerCase().includes(industry.toLowerCase()) ||
        industry.toLowerCase().includes(si.toLowerCase())
      )
    );
    if (industryMatches.length > 0) {
      score += industryMatches.length * 30;
      reasons.push(`Targeting ${industryMatches.join(', ')}`);
    }
  }

  // Function match
  if (input.target_functions && input.target_functions.length > 0) {
    const functionMatches = input.target_functions.filter(func =>
      student.target_job_functions.some(sf =>
        sf.toLowerCase().includes(func.toLowerCase()) ||
        func.toLowerCase().includes(sf.toLowerCase())
      )
    );
    if (functionMatches.length > 0) {
      score += functionMatches.length * 25;
      reasons.push(`Interested in ${functionMatches.join(', ')}`);
    }
  }

  // Skills match
  if (input.skills && input.skills.length > 0) {
    const skillMatches = input.skills.filter(skill =>
      student.skills.some(ss =>
        ss.toLowerCase().includes(skill.toLowerCase()) ||
        skill.toLowerCase().includes(ss.toLowerCase())
      )
    );
    if (skillMatches.length > 0) {
      score += skillMatches.length * 15;
      reasons.push(`Skills: ${skillMatches.join(', ')}`);
    }
  }

  // Interests match
  if (input.interests && input.interests.length > 0) {
    const interestMatches = input.interests.filter(interest =>
      student.interests.some(si =>
        si.toLowerCase().includes(interest.toLowerCase()) ||
        interest.toLowerCase().includes(si.toLowerCase())
      )
    );
    if (interestMatches.length > 0) {
      score += interestMatches.length * 10;
      reasons.push(`Common interests: ${interestMatches.join(', ')}`);
    }
  }

  // Graduation year match
  if (input.graduation_year && student.expected_grad_year === input.graduation_year) {
    score += 20;
    reasons.push(`Same graduation year (${input.graduation_year})`);
  }

  // Location match
  if (input.location) {
    const locationMatch = student.preferred_locations.some(loc =>
      loc.toLowerCase().includes(input.location!.toLowerCase()) ||
      input.location!.toLowerCase().includes(loc.toLowerCase())
    );
    if (locationMatch) {
      score += 10;
      reasons.push(`Interested in ${input.location}`);
    }
  }

  return { score, reasons };
}

/**
 * Search students tool handler
 */
export async function searchStudents(input: SearchStudentsInput): Promise<SearchStudentsResult> {
  try {
    const students = loadStudents();
    const limit = input.limit || 10;

    // Calculate match scores for all students
    const scoredStudents = students.map(student => {
      const { score, reasons } = calculateMatchScore(student, input);
      return {
        student,
        score,
        reasons,
      };
    });

    // Filter to students with any match and sort by score
    const matchedStudents = scoredStudents
      .filter(s => s.score > 0)
      .sort((a, b) => b.score - a.score)
      .slice(0, limit);

    if (matchedStudents.length === 0) {
      return {
        success: true,
        students: [],
        total_results: 0,
        message: 'No students found matching your criteria. Try broadening your search.',
      };
    }

    const results = matchedStudents.map(({ student, score, reasons }) => ({
      student_id: student.student_id,
      name: `${student.first_name} ${student.last_name}`,
      email: student.email,
      graduation_year: student.expected_grad_year,
      target_industries: student.target_industries,
      target_functions: student.target_job_functions,
      interests: student.interests,
      skills: student.skills,
      preferred_locations: student.preferred_locations,
      linkedin_url: student.linkedin_url,
      match_score: score,
      match_reasons: reasons,
    }));

    return {
      success: true,
      students: results,
      total_results: matchedStudents.length,
      message: `Found ${matchedStudents.length} student(s) matching your criteria`,
    };
  } catch (error) {
    console.error('Error searching students:', error);
    return {
      success: false,
      students: [],
      total_results: 0,
      message: error instanceof Error ? error.message : 'Failed to search students',
    };
  }
}

/**
 * Tool definition for MCP
 */
export const searchStudentsTool = {
  name: 'search_students',
  description: `Search the student directory to find peers for networking, study groups, case prep partners, or career advice.

Use this when students ask to:
- Find case interview prep partners
- Connect with peers interested in specific industries
- Form study groups
- Network with students targeting similar companies
- Find peers with specific skills or backgrounds

Returns student profiles with match scores and reasons for the match.`,
  inputSchema: {
    type: 'object',
    properties: {
      target_industries: {
        type: 'array',
        items: { type: 'string' },
        description: 'Filter by target industries (e.g., "Management Consulting", "Investment Banking", "Technology")',
      },
      target_functions: {
        type: 'array',
        items: { type: 'string' },
        description: 'Filter by target job functions (e.g., "Strategy consulting", "Product management", "Investment banking")',
      },
      skills: {
        type: 'array',
        items: { type: 'string' },
        description: 'Filter by skills (e.g., "Case interviews", "Financial modeling", "Python")',
      },
      interests: {
        type: 'array',
        items: { type: 'string' },
        description: 'Filter by interests (e.g., "Consulting", "Technology", "Sustainability")',
      },
      graduation_year: {
        type: 'number',
        description: 'Filter by expected graduation year',
      },
      location: {
        type: 'string',
        description: 'Filter by preferred location',
      },
      limit: {
        type: 'number',
        description: 'Maximum number of results to return (default: 10)',
        default: 10,
      },
    },
  },
};
