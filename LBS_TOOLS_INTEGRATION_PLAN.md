# LBS Tools Integration Plan

## Overview

This document details how to integrate five key LBS career tools into the multi-agent orchestrator system to provide contextually relevant recommendations to students. The goal is to surface the right tool at the right time based on user queries and workflow stage.

---

## Tool Inventory

### 1. VMock - AI Resume/CV Review
**URL:** Accessed via LBS Career Portal (`https://learning.london.edu/courses/11320/pages/cv-2`)

**What it does:**
- Instant AI-powered resume feedback using machine learning and NLP
- Evaluates three core aspects: Impact, Presentation, and Competencies
- Line-by-line review with specific improvement suggestions
- Keyword optimization for ATS (Applicant Tracking Systems)
- Cover letter module for job-specific customization
- LinkedIn profile optimization (Aspire module)
- Career Fit assessment for role matching

**Key Features:**
- Smart Resume Editor with instant feedback
- Resume Optimizer for targeting specific job descriptions
- Network Feedback module for sharing with advisors
- Students typically get 10 uploads per academic year

**Best Used For:**
- Initial resume drafts before human review
- ATS keyword optimization
- Pre-application resume refinement
- LinkedIn profile enhancement

---

### 2. GraduatesFirst - Online Assessment Practice
**URL:** `https://app.graduatesfirst.com/LONDON#home/overview`

**What it does:**
- Comprehensive practice platform for employer psychometric tests
- 160+ employer assessment bundles with 2,400+ unique questions
- Covers tests from SHL, IBM Kenexa, Korn Ferry, Saville, and others
- Employer-specific guides showing exactly what tests each company uses

**Test Types Available:**
- **Numerical Reasoning** - Data interpretation, percentages, ratios
- **Logical/Abstract Reasoning** - Pattern recognition, sequences
- **Verbal Reasoning** - Comprehension, inference, logic
- **Situational Judgement Tests (SJTs)** - Workplace scenario decisions
- **Diagrammatic & Spatial Tests** - Technical/engineering roles
- **Game Assessments** - Pymetrics, Arctic Shores style
- **Video Interviews** - HireVue practice
- **Coding Tests** - Technical assessments

**Employer Coverage:**
- Big 4: PwC, EY, Deloitte, KPMG
- Finance: Goldman Sachs, JPMorgan, Morgan Stanley, UBS, HSBC, Barclays
- Consulting: McKinsey, BCG, Bain
- Tech: Google, Amazon, Microsoft
- Consumer: P&G, Unilever
- 100+ more employers with specific test guides

**Key Stat:** 60-80% of candidates are rejected based on aptitude test results. Practice can improve scores by 40-80%.

**Best Used For:**
- Preparing for online assessments after applying
- Identifying employer-specific test requirements
- Building numerical/logical reasoning skills
- Practicing video interviews

---

### 3. Attensi - Behavioral Interview Simulation
**URL:** `https://portal.attensi.com/lbs/for-you`

**What it does:**
- Interactive game-based interview simulation with avatars
- Real-time behavioral scoring and feedback
- Practice fit interviews (cultural alignment, soft skills assessment)
- No scheduling required - practice anytime on mobile/tablet/laptop

**Key Features:**
- Behavior-based scoring system developed with LBS
- Self-directed practice with immediate feedback
- Realistic interview scenarios with pressure simulation
- Tracks progress showing strengths and improvement areas

**LBS Student Feedback:**
> "It's very interactive – it's not like self learning and not receiving feedback. You can put things into practice straight away"

> "I didn't have to struggle finding time in someone's calendar to practice with. That dependency element got eliminated"

**Best Used For:**
- Practicing fit/behavioral interviews (the area where most students struggle)
- Building interview confidence
- Preparing for competency-based questions
- Getting comfortable with interview pressure

**Note:** Focus is on **fit interviews** - different from case interview prep which requires human practice partners.

---

### 4. Cover Letter Resources
**URL:** `https://learning.london.edu/courses/11320/pages/application-materials-2`

**What it provides:**
- LBS templates and examples
- Industry-specific cover letter guidance
- Best practices for customization
- VMock Cover Letter module integration

**Best Used For:**
- Creating initial cover letter drafts
- Understanding industry conventions
- Customizing for specific employers

---

### 5. Peer Leaders Directory
**URL:** `https://lbs.12twenty.com/appointments/`

**What it provides:**
- Access to trained peer mentors (current students who've been through recruiting)
- Bookable appointments for 1:1 support

**Services Offered:**
- CV/Resume reviews (human feedback after VMock)
- Cover letter feedback
- Case interview practice (consulting, PE, VC)
- Industry-specific insights
- Internship conversion strategies
- Networking advice
- General career guidance

**Key Advantage:** Peer leaders have recent firsthand experience with recruiting processes and can share what actually worked for them.

**Best Used For:**
- Human feedback after AI tool optimization
- Case interview practice partners
- Industry-specific advice from recent recruits
- Networking introductions
- Insider tips on specific employers

---

## Integration Strategy by Agent

### 1. Resource Scout Agent Enhancements

**Current Role:** Read-only resource lookup from `resources/` directory

**Proposed Enhancements:**

Add tool recommendations as a "Next Actions" section in responses. When returning resources, also suggest relevant LBS tools.

```markdown
## Suggested LBS Tools

Based on your query, these tools may help:

**VMock** - Get AI feedback on your resume before the application deadline
→ Access: LBS Career Portal > CV Resources

**GraduatesFirst** - McKinsey uses SHL tests. Practice before your deadline.
→ Access: https://app.graduatesfirst.com/LONDON
```

**Trigger Conditions:**

| Query Type | Tool to Recommend |
|------------|-------------------|
| Resume/CV help | VMock + Peer Leaders |
| Cover letter help | Cover Letter resources + VMock CL module + Peer Leaders |
| Interview prep (fit/behavioral) | Attensi |
| Interview prep (case) | Peer Leaders + case resources |
| Online assessment prep | GraduatesFirst |
| Networking help | Peer Leaders |
| LinkedIn optimization | VMock Aspire |
| Application strategy | All relevant tools based on stage |

---

### 2. CareersPlus Agent Enhancements

**Current Role:** Job search, applications, events via MCP tools

**Proposed Enhancements:**

When returning job results or before application actions, provide contextual tool recommendations.

#### Job Search Results Enhancement

After `search_jobs` returns results, add:

```markdown
## Prepare for These Applications

**For McKinsey Strategy Consultant:**
- [ ] Optimize resume for ATS → VMock Resume Optimizer
- [ ] Practice McKinsey PST → GraduatesFirst (SHL Numerical + Logical)
- [ ] Prepare fit interview → Attensi behavioral simulation
- [ ] Find case prep partner → Peer Leaders Directory
```

#### Pre-Application Recommendations

Before `apply_to_job`, check:
1. Does employer use online assessments? → Recommend GraduatesFirst
2. Is this a competitive role? → Recommend VMock for resume optimization
3. What interview format? → Recommend Attensi (fit) or Peer Leaders (case)

#### Employer-Specific Assessment Mapping

Create a lookup for common LBS target employers:

```javascript
const employerAssessments = {
  "McKinsey": {
    tests: ["Problem Solving Test (PST)", "Digital Assessment Game"],
    graduatesFirst: "https://www.graduatesfirst.com/mckinsey-problem-solving-test",
    prepTime: "2-3 weeks recommended"
  },
  "Goldman Sachs": {
    tests: ["HireVue Video Interview", "Numerical Reasoning"],
    graduatesFirst: "https://www.graduatesfirst.com/goldman-sachs-tests",
    prepTime: "1-2 weeks recommended"
  },
  "BCG": {
    tests: ["BCG Online Case", "Chatbot Interview"],
    graduatesFirst: "https://www.graduatesfirst.com/bcg-tests",
    prepTime: "2-3 weeks recommended"
  },
  // ... more employers
};
```

#### Event Registration Enhancement

After `register_for_event`, if it's a recruiting event:

```markdown
## Before the Event

- Polish your elevator pitch → Practice on Attensi
- Update your resume → Run through VMock
- Research the company → [Company Research Framework resource]
```

---

### 3. Networking Agent Enhancements

**Current Role:** Alumni/student connections via `search_alumni` and `search_students`

**Proposed Enhancements:**

When helping with networking strategy, recommend Peer Leaders for:
- Industry-specific advice
- Company introductions
- Informational interview prep

```markdown
## Networking Next Steps

I found 5 alumni at Bain & Company. Before reaching out:

1. **Polish your pitch** → Practice your elevator pitch on Attensi
2. **Update your LinkedIn** → Use VMock Aspire for optimization
3. **Get insider tips** → Book a Peer Leader who recruited at Bain

**Book a Peer Leader:** https://lbs.12twenty.com/appointments/
Filter by: Industry (Consulting) + Company (Bain)
```

---

### 4. Interview Coach Agent Enhancements

**Current Role:** Interview preparation and practice

**Proposed Enhancements:**

This agent should be the primary router to interview tools based on interview type.

#### Interview Type Detection & Tool Mapping

```javascript
const interviewToolMap = {
  "fit": {
    primary: "Attensi",
    description: "Practice behavioral questions with AI feedback",
    url: "https://portal.attensi.com/lbs/for-you"
  },
  "behavioral": {
    primary: "Attensi",
    description: "Competency-based interview simulation",
    url: "https://portal.attensi.com/lbs/for-you"
  },
  "case": {
    primary: "Peer Leaders",
    description: "Book case practice with trained peer mentors",
    url: "https://lbs.12twenty.com/appointments/"
  },
  "technical": {
    primary: "GraduatesFirst",
    description: "Practice coding tests and technical assessments",
    url: "https://app.graduatesfirst.com/LONDON"
  },
  "video": {
    primary: "GraduatesFirst",
    description: "HireVue and video interview practice",
    url: "https://app.graduatesfirst.com/LONDON"
  }
};
```

#### Pre-Interview Checklist Generation

When user mentions upcoming interview:

```markdown
## Your Interview Prep Checklist

**Interview:** McKinsey - Round 1 (Case + Fit)

### 7 Days Before
- [ ] Resume refresh → VMock (targeting McKinsey JD)
- [ ] Start case practice → Book 3 Peer Leader sessions
- [ ] Review fit questions → LBS Case & Fit Q&A Guide

### 3 Days Before
- [ ] Daily fit practice → 20 mins on Attensi
- [ ] Final case reps → Peer Leader sessions
- [ ] Research latest McKinsey news

### Day Before
- [ ] Light Attensi practice (confidence building)
- [ ] Review your stories (STAR format)
- [ ] Logistics check (Zoom setup, outfit)

**Book Peer Leaders Now:** https://lbs.12twenty.com/appointments/
```

---

### 5. Main Orchestrator Enhancements

**Current Role:** Interprets requests, decomposes tasks, delegates to sub-agents, synthesizes results

**Proposed Enhancements:**

#### Career Stage Detection

Detect where user is in their career journey and surface appropriate tools:

```javascript
const careerStages = {
  "exploration": {
    // Learning about industries/roles
    tools: ["Resource Scout", "VMock Career Fit"]
  },
  "preparation": {
    // Building skills, preparing materials
    tools: ["VMock", "GraduatesFirst", "Attensi", "Peer Leaders"]
  },
  "application": {
    // Actively applying to jobs
    tools: ["VMock Resume Optimizer", "CareersPlus"]
  },
  "interview": {
    // Interview stage
    tools: ["Attensi", "Peer Leaders", "Interview Coach"]
  },
  "decision": {
    // Evaluating offers
    tools: ["Peer Leaders", "Salary Negotiation resources"]
  }
};
```

#### Proactive Tool Suggestions

When synthesizing sub-agent results, add tool recommendations:

```markdown
## Summary

[Sub-agent results synthesized here]

---

## Recommended Next Steps

Based on your goal of landing a consulting internship at BCG:

| Priority | Action | Tool | Time Needed |
|----------|--------|------|-------------|
| 1 | Optimize resume for BCG | VMock | 30 mins |
| 2 | Practice online case | GraduatesFirst | 2 hrs/week |
| 3 | Book case practice | Peer Leaders | 3 sessions |
| 4 | Prepare fit answers | Attensi | 20 mins/day |

**Quick Links:**
- VMock: LBS Career Portal > CV Resources
- GraduatesFirst: https://app.graduatesfirst.com/LONDON
- Attensi: https://portal.attensi.com/lbs/for-you
- Peer Leaders: https://lbs.12twenty.com/appointments/
```

---

## Response Pattern Templates

### Template 1: Job Application Response

```markdown
## Job Found: [Job Title] at [Company]

[Job details...]

---

## Application Preparation

### Resume Optimization
**Tool:** VMock Resume Optimizer
**Why:** [Company] uses ATS scanning. Optimize keywords for this JD.
**Action:** Upload resume with this job description → get targeted feedback

### Assessment Preparation
**Tool:** GraduatesFirst
**Why:** [Company] uses [Test Type] tests in Round 1
**Action:** Start practicing [specific test] at least 2 weeks before applying
**Link:** [Direct link to employer page if available]

### Interview Preparation
**Tool:** Attensi + Peer Leaders
**Why:** [Company] has 2-stage interviews: [Fit] + [Case/Technical]
**Action:**
- Attensi daily for fit prep (20 mins)
- Book 3 Peer Leader sessions for [case/technical] practice

### Cover Letter
**Tool:** VMock Cover Letter Module
**Why:** Consulting roles require tailored cover letters
**Action:** Generate draft → refine with Peer Leader feedback
```

### Template 2: Interview Prep Response

```markdown
## Interview Prep Plan: [Company] - [Round]

### Your Interview Type: [Fit/Case/Technical/Mixed]

---

### Tool-Based Preparation

**Primary Tool: [Attensi/GraduatesFirst/Peer Leaders]**
- What to practice: [Specific focus areas]
- Time commitment: [X hours total / Y mins per day]
- Access: [URL]

**Supporting Tool: [Secondary tool]**
- What to practice: [Specific focus areas]
- Access: [URL]

---

### Preparation Timeline

**Week 1:**
- [ ] [Specific actions with tools]

**Week 2:**
- [ ] [Specific actions with tools]

**Final 48 Hours:**
- [ ] Light practice on Attensi (confidence, not cramming)
- [ ] Review your prepared stories
- [ ] Rest and logistics prep
```

### Template 3: Resume/CV Help Response

```markdown
## CV Optimization Path

### Step 1: AI Review (VMock)
**Purpose:** Get instant, line-by-line feedback
**Focus areas:** Impact statements, ATS keywords, formatting
**Time:** 30-45 minutes
**Access:** LBS Career Portal > CV Resources

### Step 2: Industry Optimization
**Purpose:** Tailor for [Consulting/Banking/Tech]
**Resource:** [Specific resume template from resources]
**VMock feature:** Resume Optimizer with target JD

### Step 3: Human Review (Peer Leaders)
**Purpose:** Get feedback from someone who landed similar roles
**Book:** https://lbs.12twenty.com/appointments/
**Ask for:**
- Industry-specific feedback
- What actually got them interviews
- Common mistakes to avoid

### Step 4: Final Polish
**Purpose:** Last check before applications
**Tool:** VMock (final upload of 10)
**Focus:** Verify all feedback implemented
```

### Template 4: Networking Assistance Response

```markdown
## Networking Strategy: [Industry/Company]

[Alumni/connections found...]

---

## Before You Reach Out

### Polish Your Presence
1. **LinkedIn:** Use VMock Aspire for optimization
2. **Elevator Pitch:** Practice on Attensi (30-second intro)
3. **CV:** Have VMock-optimized version ready to share

### Get Insider Tips First
**Book a Peer Leader** who recruited at [Company]
- Get the inside scoop on culture
- Learn what questions to ask
- Get potential warm introductions

**Peer Leaders:** https://lbs.12twenty.com/appointments/
Filter by: [Industry] + [Company if available]

### Prepare Your Ask
[Networking conversation guidance...]
```

---

## Data Model Enhancements

### New: LBS Tools Reference Data

Add to MCP server or as a shared resource:

```typescript
interface LBSTool {
  id: string;
  name: string;
  url: string;
  description: string;
  bestFor: string[];
  accessInstructions: string;
  timeInvestment: string;
}

const lbsTools: LBSTool[] = [
  {
    id: "vmock",
    name: "VMock",
    url: "https://learning.london.edu/courses/11320/pages/cv-2",
    description: "AI-powered resume and cover letter feedback",
    bestFor: ["resume-optimization", "cover-letter", "linkedin", "ats-keywords"],
    accessInstructions: "LBS Career Portal > CV Resources",
    timeInvestment: "30-45 mins per review"
  },
  {
    id: "graduatesfirst",
    name: "GraduatesFirst",
    url: "https://app.graduatesfirst.com/LONDON",
    description: "Online assessment practice for employer tests",
    bestFor: ["numerical-tests", "logical-tests", "sjt", "video-interviews", "psychometrics"],
    accessInstructions: "Direct link with LBS credentials",
    timeInvestment: "2-3 hours/week for 2-3 weeks"
  },
  {
    id: "attensi",
    name: "Attensi",
    url: "https://portal.attensi.com/lbs/for-you",
    description: "Behavioral interview simulation with AI feedback",
    bestFor: ["fit-interviews", "behavioral-interviews", "elevator-pitch", "confidence-building"],
    accessInstructions: "Direct link with LBS credentials",
    timeInvestment: "15-20 mins daily"
  },
  {
    id: "peer-leaders",
    name: "Peer Leaders Directory",
    url: "https://lbs.12twenty.com/appointments/",
    description: "Book 1:1 sessions with trained peer mentors",
    bestFor: ["cv-review", "case-prep", "industry-insights", "networking", "human-feedback"],
    accessInstructions: "Book appointments through Career Portal",
    timeInvestment: "30-60 min sessions"
  },
  {
    id: "cover-letters",
    name: "Cover Letter Resources",
    url: "https://learning.london.edu/courses/11320/pages/application-materials-2",
    description: "Templates and guidance for cover letters",
    bestFor: ["cover-letter", "application-materials"],
    accessInstructions: "LBS Career Portal > Application Materials",
    timeInvestment: "1-2 hours per letter"
  }
];
```

### New: Employer Assessment Mapping

```typescript
interface EmployerAssessment {
  employer: string;
  assessmentTypes: string[];
  testProvider?: string;
  graduatesFirstGuide?: string;
  prepTimeWeeks: number;
  notes?: string;
}

const employerAssessments: EmployerAssessment[] = [
  {
    employer: "McKinsey",
    assessmentTypes: ["Problem Solving Test", "Digital Assessment Game", "Fit Interview", "Case Interview"],
    testProvider: "Proprietary",
    graduatesFirstGuide: "https://www.graduatesfirst.com/mckinsey-problem-solving-test",
    prepTimeWeeks: 3,
    notes: "PST is unique to McKinsey - very analytical"
  },
  {
    employer: "BCG",
    assessmentTypes: ["Online Case (Casey)", "Chatbot Interview", "Fit Interview", "Case Interview"],
    testProvider: "Proprietary",
    graduatesFirstGuide: "https://www.graduatesfirst.com/bcg-tests",
    prepTimeWeeks: 3,
    notes: "Casey is an interactive online case"
  },
  {
    employer: "Bain",
    assessmentTypes: ["SOVA Assessment", "Fit Interview", "Case Interview"],
    testProvider: "SOVA",
    graduatesFirstGuide: "https://www.graduatesfirst.com/bain-tests",
    prepTimeWeeks: 2
  },
  {
    employer: "Goldman Sachs",
    assessmentTypes: ["HireVue Video Interview", "Numerical Reasoning", "Fit Interview", "Technical Interview"],
    testProvider: "HireVue + SHL",
    graduatesFirstGuide: "https://www.graduatesfirst.com/goldman-sachs-tests",
    prepTimeWeeks: 2
  },
  {
    employer: "JPMorgan",
    assessmentTypes: ["Pymetrics Games", "HireVue", "Numerical Reasoning"],
    testProvider: "Pymetrics + HireVue",
    graduatesFirstGuide: "https://www.graduatesfirst.com/jpmorgan-tests",
    prepTimeWeeks: 2
  },
  {
    employer: "Morgan Stanley",
    assessmentTypes: ["Numerical Reasoning", "Verbal Reasoning", "HireVue"],
    testProvider: "SHL",
    graduatesFirstGuide: "https://www.graduatesfirst.com/morgan-stanley-tests",
    prepTimeWeeks: 2
  },
  {
    employer: "Google",
    assessmentTypes: ["Coding Assessment", "Googliness Interview", "Technical Interview"],
    testProvider: "Proprietary",
    prepTimeWeeks: 4,
    notes: "Heavy focus on data structures and algorithms"
  },
  {
    employer: "Amazon",
    assessmentTypes: ["Online Assessment", "Leadership Principles Interview", "Technical Interview"],
    testProvider: "Proprietary",
    graduatesFirstGuide: "https://www.graduatesfirst.com/amazon-tests",
    prepTimeWeeks: 3,
    notes: "Focus heavily on Leadership Principles"
  },
  {
    employer: "Deloitte",
    assessmentTypes: ["Immersive Online Assessment", "Job Simulation", "Partner Interview"],
    testProvider: "Proprietary",
    graduatesFirstGuide: "https://www.graduatesfirst.com/deloitte-tests",
    prepTimeWeeks: 2
  },
  {
    employer: "PwC",
    assessmentTypes: ["Game-based Assessment", "Video Interview", "Assessment Centre"],
    testProvider: "Arctic Shores",
    graduatesFirstGuide: "https://www.graduatesfirst.com/pwc-job-tests",
    prepTimeWeeks: 2
  }
  // Add more employers as needed
];
```

---

## Implementation Priorities

### Phase 1: Core Integration (High Impact, Low Effort)
1. **Add tool URLs to agent prompts** - Simple prompt engineering
2. **Create response templates** - Standardize tool recommendations
3. **Add tool metadata file** - Central reference for all agents

### Phase 2: Smart Recommendations (Medium Effort)
1. **Employer assessment mapping** - Link jobs to specific prep tools
2. **Career stage detection** - Suggest tools based on journey stage
3. **Interview type routing** - Direct to right tool for interview type

### Phase 3: Deep Integration (Higher Effort)
1. **Canvas system integration** - Save tool-based prep plans to canvas
2. **Task tracker integration** - Add tool-based tasks to tracker
3. **Progress tracking** - Track which tools user has accessed

---

## Prompt Engineering Changes

### Resource Scout System Prompt Addition

```markdown
## LBS Tool Recommendations

When providing resources, also recommend relevant LBS career tools:

- **Resume/CV queries** → Recommend VMock first, then Peer Leaders for human review
- **Interview prep queries** → Recommend Attensi (fit) or Peer Leaders (case)
- **Assessment prep queries** → Recommend GraduatesFirst with employer-specific link
- **Networking queries** → Recommend Peer Leaders for insider tips

Always provide:
1. Tool name and purpose
2. Access URL or instructions
3. Suggested time investment
4. Why it helps for their specific query
```

### CareersPlus System Prompt Addition

```markdown
## Pre-Application Guidance

When returning job results, check for employer-specific preparation:

1. **Assessment requirements** - Does employer use online tests?
   - If yes, recommend GraduatesFirst with employer-specific guide
   - Include prep time recommendation

2. **Interview format** - What type of interviews does employer use?
   - Fit/Behavioral → Attensi
   - Case → Peer Leaders
   - Technical → GraduatesFirst (coding) + resources

3. **Application materials** - Help optimize before applying
   - Resume → VMock Resume Optimizer
   - Cover Letter → VMock CL module + Cover Letter resources

Include tool recommendations as a "Preparation Checklist" after job results.
```

### Interview Coach System Prompt Addition

```markdown
## Interview Tool Routing

Match interview types to LBS tools:

| Interview Type | Primary Tool | Supporting Tool |
|----------------|--------------|-----------------|
| Fit/Behavioral | Attensi | Interview resources |
| Case | Peer Leaders | Casebooks, frameworks |
| Technical | GraduatesFirst | Coding resources |
| Video/HireVue | GraduatesFirst | Attensi (for delivery) |
| Assessment Centre | GraduatesFirst | Peer Leaders |

For every interview prep query:
1. Identify interview type(s)
2. Recommend primary tool with access link
3. Suggest supporting resources
4. Provide time-based preparation plan
5. Recommend Peer Leaders for human practice
```

### Networking Agent System Prompt Addition

```markdown
## Pre-Networking Preparation

Before providing alumni/student connections, recommend:

1. **LinkedIn Optimization** → VMock Aspire module
2. **Elevator Pitch** → Attensi practice
3. **Industry Insights** → Peer Leaders who work in target industry

When providing connections, add:
- "Before reaching out, book a Peer Leader session to get insider tips on [company/industry]"
- Link to Peer Leaders Directory
```

---

## Success Metrics

Track effectiveness of tool integration:

1. **Tool mention rate** - How often agents recommend tools
2. **Tool diversity** - Are all tools being recommended appropriately
3. **Contextual accuracy** - Are right tools suggested for right situations
4. **User feedback** - Are recommendations helpful

---

## Open Questions for User Input

1. **VMock access** - Is VMock available to all LBS students? What's the exact access path?

2. **Peer Leaders availability** - How quickly can students book? Any capacity constraints?

3. **GraduatesFirst employer coverage** - Should we maintain a curated list of LBS target employers with their specific tests?

4. **Attensi modules** - Are there specific modules beyond fit interviews (elevator pitch, etc.)?

5. **Tool prioritization** - When multiple tools are relevant, what's the preferred recommendation order?

6. **Integration depth** - Should agents link directly to tools or provide instructions to access via Career Portal?

---

## Next Steps

1. **Review this plan** - Confirm approach and priorities
2. **Fill in access details** - Exact URLs and access instructions for each tool
3. **Confirm employer list** - Which employers to include in assessment mapping
4. **Update agent prompts** - Implement prompt engineering changes
5. **Create tool metadata** - Add to MCP server or shared resources
6. **Test integrations** - Verify recommendations are contextually appropriate

---

## Sources

- [GraduatesFirst](https://www.graduatesfirst.com/) - Assessment practice platform
- [VMock](https://www.vmock.com/) - AI resume review platform
- [Attensi LBS Success Story](https://attensi.com/success-stories/professional-financial-services/practice-makes-perfect-for-london-business-school-students/) - Interview simulation details
- [Attensi LBS Announcement](https://finance.yahoo.com/news/simulation-helping-lbs-students-perform-083000513.html) - Student testimonials
