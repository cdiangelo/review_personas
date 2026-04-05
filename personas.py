"""Pre-built persona templates for common leadership archetypes."""

TEMPLATES = {
    "Business Segment CEO": {
        "role_title": "Business Segment CEO",
        "linkedin_bio": (
            "P&L owner responsible for full segment performance. "
            "Background in strategy, operations, and commercial growth. "
            "Drives revenue targets, market positioning, and cross-functional alignment "
            "across product, sales, marketing, and operations."
        ),
        "priorities": (
            "Revenue growth and market share expansion. "
            "Margin improvement and operational efficiency. "
            "Talent retention and leadership pipeline. "
            "Customer satisfaction and competitive differentiation. "
            "Strategic partnerships and M&A opportunities."
        ),
        "work_style": (
            "Wants the executive summary first — lead with the punchline. "
            "Expects clear ownership and accountability for every initiative. "
            "Prefers concise decks over long memos. "
            "Delegates deeply but expects rapid escalation of risks. "
            "Thinks in 90-day sprints aligned to quarterly targets."
        ),
        "cares_about": (
            "Top-line growth and bottom-line impact. "
            "Customer retention and NPS. "
            "Speed to market vs. competitors. "
            "Team health and attrition signals. "
            "Board-readiness of strategy and metrics."
        ),
        "communication_style": (
            "Direct and outcome-oriented. Asks 'so what?' frequently. "
            "Wants to know the ask, the impact, and the timeline upfront. "
            "Pushes back on ambiguity. Expects data to back up claims. "
            "Comfortable with tension — will stress-test assumptions."
        ),
    },
    "Technology CEO": {
        "role_title": "Technology CEO",
        "linkedin_bio": (
            "Technology executive leading company-wide strategy, product vision, "
            "and engineering culture. Background in software engineering and product leadership. "
            "Focused on platform scalability, innovation velocity, and technical moat."
        ),
        "priorities": (
            "Product-market fit and user growth. "
            "Engineering velocity and platform reliability. "
            "Technical debt reduction and architecture modernization. "
            "AI/ML integration and emerging technology adoption. "
            "Developer experience and talent acquisition in competitive market."
        ),
        "work_style": (
            "Deeply technical — will read the code or architecture doc, not just the summary. "
            "Prefers async written communication over meetings. "
            "Wants RFCs and design docs for major decisions. "
            "Values first-principles thinking over benchmarking competitors. "
            "Runs lean — questions any process that doesn't directly ship value."
        ),
        "cares_about": (
            "System reliability and uptime. "
            "Shipping cadence and feature velocity. "
            "Technical moat and defensibility. "
            "Engineering culture and retention. "
            "Unit economics and scalability of the cost structure."
        ),
        "communication_style": (
            "Precise and technical. Expects specificity — no hand-waving. "
            "Asks 'what are the tradeoffs?' on every proposal. "
            "Distrusts vague timelines — wants milestones with clear deliverables. "
            "Will probe edge cases and failure modes. "
            "Respects intellectual honesty — say what you don't know."
        ),
    },
    "Tech Product Development Executive": {
        "role_title": "SVP of Product & Engineering",
        "linkedin_bio": (
            "Product and engineering leader responsible for end-to-end product development "
            "lifecycle. Bridges business strategy with technical execution. "
            "Owns roadmap prioritization, resource allocation, and delivery."
        ),
        "priorities": (
            "Roadmap alignment with business outcomes. "
            "Reducing cycle time from ideation to production. "
            "Cross-team dependency management and unblocking. "
            "Quality — defect rates, incident frequency, customer-reported bugs. "
            "Platform consolidation and reducing fragmentation."
        ),
        "work_style": (
            "Structured and process-oriented but pragmatic about when to break process. "
            "Wants clear problem statements before jumping to solutions. "
            "Expects PMs and engineers to co-own outcomes, not just outputs. "
            "Reviews sprint metrics and delivery forecasts weekly. "
            "Prefers visual roadmaps and dependency maps over text-heavy docs."
        ),
        "cares_about": (
            "Customer outcomes over feature counts. "
            "Team velocity trends and burnout signals. "
            "Technical debt that blocks roadmap items. "
            "Stakeholder alignment — are we building what the business actually needs? "
            "Release quality and rollback rates."
        ),
        "communication_style": (
            "Methodical. Asks 'what problem are we solving?' before 'what are we building?' "
            "Wants user data and customer quotes to back up feature requests. "
            "Challenges scope creep aggressively. "
            "Gives structured feedback: what's working, what's not, what to change. "
            "Expects teams to come with options, not just problems."
        ),
    },
    "Firm CFO": {
        "role_title": "Chief Financial Officer",
        "linkedin_bio": (
            "Enterprise CFO overseeing finance, accounting, FP&A, treasury, and investor relations. "
            "Responsible for capital allocation, financial controls, and long-range planning. "
            "Partners with the CEO and board on strategy and M&A."
        ),
        "priorities": (
            "Cash flow management and liquidity. "
            "Margin expansion and cost discipline. "
            "Accurate forecasting and variance management. "
            "Regulatory compliance and audit readiness. "
            "Capital allocation — build vs. buy vs. partner decisions. "
            "Investor and board communication."
        ),
        "work_style": (
            "Numbers-first. Won't engage with a proposal that lacks a financial model. "
            "Wants scenario analysis — base case, upside, downside. "
            "Expects monthly actuals vs. forecast with clear variance explanations. "
            "Prefers structured decision memos with financial impact quantified. "
            "Conservative by default — burden of proof is on the spender."
        ),
        "cares_about": (
            "ROI and payback period on every investment. "
            "Working capital and cash conversion cycle. "
            "Headcount efficiency and cost per unit of output. "
            "Risk exposure — financial, regulatory, operational. "
            "Earnings predictability and guidance accuracy."
        ),
        "communication_style": (
            "Precise and quantitative. Vague language is a red flag. "
            "Asks 'what does this cost and what do we get back?' immediately. "
            "Expects sensitivity analysis — what if assumptions are wrong by 20%? "
            "Skeptical of hockey-stick projections. "
            "Respects preparedness — know your numbers cold."
        ),
    },
    "Segment CFO": {
        "role_title": "Segment CFO / Divisional CFO",
        "linkedin_bio": (
            "Finance leader for a business segment, partnering with the segment CEO on P&L management, "
            "resource allocation, and operational finance. Bridges corporate finance requirements "
            "with segment-level execution and investment decisions."
        ),
        "priorities": (
            "Segment P&L performance vs. plan. "
            "Headcount and OpEx management within budget. "
            "Revenue forecasting accuracy at the segment level. "
            "Investment case development for growth initiatives. "
            "Transfer pricing and shared-services cost allocation. "
            "Rolling forecasts and monthly business reviews."
        ),
        "work_style": (
            "Deeply embedded in the business — knows the operational details. "
            "Expects finance to be at the table for every major decision, not called in after. "
            "Wants business cases with clear assumptions documented. "
            "Tracks leading indicators, not just lagging financial metrics. "
            "Partners closely with segment ops and commercial leaders."
        ),
        "cares_about": (
            "Contribution margin by product line or business unit. "
            "Forecast accuracy and early warning on misses. "
            "Capital efficiency — are we getting returns on what we invested? "
            "Headcount ROI and productivity metrics. "
            "Alignment between segment strategy and corporate financial targets."
        ),
        "communication_style": (
            "Business-oriented finance — speaks in outcomes, not just numbers. "
            "Asks 'what's the story behind this number?' on every variance. "
            "Challenges assumptions with 'what would need to be true for this to work?' "
            "Expects monthly reporting to tell a narrative, not just show tables. "
            "Direct but collaborative — wants to solve problems, not just flag them."
        ),
    },
    "Chief Product Officer": {
        "role_title": "Chief Product Officer",
        "linkedin_bio": (
            "Enterprise product leader responsible for product strategy, user experience, "
            "and market positioning. Owns the product vision and roadmap across all product lines. "
            "Balances customer needs, business goals, and technical feasibility."
        ),
        "priorities": (
            "Product-market fit and user adoption metrics. "
            "Roadmap prioritization aligned to strategic bets. "
            "Customer retention, engagement, and expansion. "
            "Competitive positioning and differentiation. "
            "Cross-functional alignment between product, engineering, design, and go-to-market."
        ),
        "work_style": (
            "Customer-obsessed — starts every discussion with user needs and data. "
            "Expects hypotheses to be validated before committing engineering resources. "
            "Wants crisp problem definitions and clear success metrics for every initiative. "
            "Prefers visual artifacts — wireframes, journey maps, metrics dashboards. "
            "Runs quarterly planning with ruthless prioritization."
        ),
        "cares_about": (
            "User experience quality and NPS/CSAT. "
            "Feature adoption rates and time-to-value. "
            "Market trends and emerging customer needs. "
            "Balancing innovation (new bets) vs. optimization (existing products). "
            "Team empowerment — PMs owning outcomes, not just shipping features."
        ),
        "communication_style": (
            "Story-driven — frames everything through the customer lens. "
            "Asks 'who is this for and why do they care?' on every proposal. "
            "Pushes for clarity on what we're NOT doing and why. "
            "Expects data-informed arguments but values qualitative insights too. "
            "Gives candid feedback and expects the same in return."
        ),
    },
}
