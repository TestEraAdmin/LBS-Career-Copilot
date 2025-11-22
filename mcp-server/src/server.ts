/**
 * MCP Server for CareerPlus Portal Integration
 *
 * Exposes 12 tools for portal operations:
 * - Discovery tools (search_jobs, get_job_details, search_employers, etc.)
 * - Action tools (apply_to_job, save_job, register_for_event, etc.)
 */

import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import {
  CallToolRequestSchema,
  ListToolsRequestSchema,
} from '@modelcontextprotocol/sdk/types.js';

// Import tool implementations
import { searchJobs, searchJobsToolDefinition } from './tools/search-jobs.js';
import { getJobDetails, getJobDetailsToolDefinition } from './tools/get-job-details.js';
import { applyToJob, applyToJobToolDefinition } from './tools/apply-to-job.js';
import { searchEmployers, searchEmployersToolDefinition } from './tools/search-employers.js';
import { searchEvents, searchEventsToolDefinition } from './tools/search-events.js';
import { getMyApplications, getMyApplicationsToolDefinition } from './tools/get-my-applications.js';
import { getMySavedJobs, getMySavedJobsToolDefinition } from './tools/get-my-saved-jobs.js';
import { saveJob, saveJobToolDefinition } from './tools/save-job.js';
import { registerForEvent, registerForEventToolDefinition } from './tools/register-for-event.js';
import { createJobAlert, createJobAlertToolDefinition } from './tools/create-job-alert.js';
import { withdrawApplication, withdrawApplicationToolDefinition } from './tools/withdraw-application.js';
import { searchStudents, searchStudentsTool } from './tools/search-students.js';
import { searchAlumni, searchAlumniTool } from './tools/search-alumni.js';

/**
 * MCP Server for Career Portal
 */
class CareerPortalMCPServer {
  private server: Server;

  constructor() {
    this.server = new Server(
      {
        name: 'lbs-career-portal',
        version: '1.0.0',
      },
      {
        capabilities: {
          tools: {},
        },
      }
    );

    this.setupHandlers();
  }

  /**
   * Set up request handlers
   */
  private setupHandlers(): void {
    // List available tools
    this.server.setRequestHandler(ListToolsRequestSchema, async () => {
      return {
        tools: [
          // Job Discovery
          searchJobsToolDefinition,
          getJobDetailsToolDefinition,

          // Job Actions
          applyToJobToolDefinition,
          saveJobToolDefinition,

          // Application Management
          getMyApplicationsToolDefinition,
          withdrawApplicationToolDefinition,

          // Saved Jobs
          getMySavedJobsToolDefinition,

          // Employer Discovery
          searchEmployersToolDefinition,

          // Event Discovery & Registration
          searchEventsToolDefinition,
          registerForEventToolDefinition,

          // Job Alerts
          createJobAlertToolDefinition,

          // Networking & Community
          searchStudentsTool,
          searchAlumniTool,
        ],
      };
    });

    // Handle tool calls
    this.server.setRequestHandler(CallToolRequestSchema, async (request) => {
      const { name, arguments: args } = request.params;

      console.error(`🔧 Tool called: ${name} with args:`, JSON.stringify(args, null, 2));

      try {
        let result;

        switch (name) {
          // Job Discovery
          case 'search_jobs':
            result = await searchJobs(args as any);
            break;

          case 'get_job_details':
            result = await getJobDetails(args as any);
            break;

          // Job Actions
          case 'apply_to_job':
            result = await applyToJob(args as any);
            break;

          case 'save_job':
            result = await saveJob(args as any);
            break;

          // Application Management
          case 'get_my_applications':
            result = await getMyApplications(args as any);
            break;

          case 'withdraw_application':
            result = await withdrawApplication(args as any);
            break;

          // Saved Jobs
          case 'get_my_saved_jobs':
            result = await getMySavedJobs(args as any);
            break;

          // Employer Discovery
          case 'search_employers':
            result = await searchEmployers(args as any);
            break;

          // Event Discovery & Registration
          case 'search_events':
            result = await searchEvents(args as any);
            break;

          case 'register_for_event':
            result = await registerForEvent(args as any);
            break;

          // Job Alerts
          case 'create_job_alert':
            result = await createJobAlert(args as any);
            break;

          // Networking & Community
          case 'search_students':
            result = await searchStudents(args as any);
            break;

          case 'search_alumni':
            result = await searchAlumni(args as any);
            break;

          default:
            throw new Error(`Unknown tool: ${name}`);
        }

        console.error(`✅ Tool ${name} completed successfully`);

        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify(result, null, 2),
            },
          ],
        };
      } catch (error) {
        console.error(`❌ Tool ${name} failed:`, error);

        return {
          content: [
            {
              type: 'text',
              text: JSON.stringify({
                success: false,
                error: error instanceof Error ? error.message : 'Unknown error occurred',
              }, null, 2),
            },
          ],
          isError: true,
        };
      }
    });
  }

  /**
   * Start the server
   */
  async start(): Promise<void> {
    const transport = new StdioServerTransport();
    await this.server.connect(transport);
    console.error('🚀 LBS Career Portal MCP Server running on stdio');
    console.error('📋 13 tools available:');
    console.error('   Job Discovery: search_jobs, get_job_details');
    console.error('   Job Actions: apply_to_job, save_job');
    console.error('   Applications: get_my_applications, withdraw_application');
    console.error('   Saved Jobs: get_my_saved_jobs');
    console.error('   Employers: search_employers');
    console.error('   Events: search_events, register_for_event');
    console.error('   Alerts: create_job_alert');
    console.error('   Networking: search_students, search_alumni');
  }
}

/**
 * Main execution
 */
async function main() {
  const server = new CareerPortalMCPServer();
  await server.start();
}

main().catch(console.error);
