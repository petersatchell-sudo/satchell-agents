export const meta = {
  name: 'twin-crucible-dossier',
  description: 'Twin Crucible engagement-engine: two independently-briefed research agents build a dossier on a prospect, then adversarially red-team and merge it across 5 rounds into a provenance-tagged master ready for human arbitration.',
  phases: [
    { title: 'Independent Research' },
    { title: 'Initial Merge' },
    { title: 'Red-Team Rounds' },
    { title: 'Final Packaging' },
  ],
}

const FINDING_ITEM = {
  type: 'object',
  properties: {
    claim: { type: 'string' },
    category: { type: 'string', description: 'e.g. financials, leadership, pain-points, tech-stack, competitors, risk, buying-signal, culture-fit' },
    evidence: { type: 'string' },
    source: { type: 'string', description: 'URL or citation description; say "none found" if inferred, do not invent one' },
    confidence: { type: 'string', enum: ['high', 'medium', 'low'] },
  },
  required: ['claim', 'category', 'evidence', 'confidence'],
}

const RESEARCH_SCHEMA = {
  type: 'object',
  properties: {
    findings: { type: 'array', items: FINDING_ITEM },
    summary: { type: 'string' },
    methodology_note: { type: 'string', description: 'what angle/approach this agent took and why' },
  },
  required: ['findings', 'summary', 'methodology_note'],
}

const CRITIQUE_SCHEMA = {
  type: 'object',
  properties: {
    corrections: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          target_claim: { type: 'string' },
          issue: { type: 'string' },
          resolution: { type: 'string' },
          severity: { type: 'string', enum: ['fatal', 'moderate', 'minor'] },
        },
        required: ['target_claim', 'issue', 'resolution', 'severity'],
      },
    },
    corroborations: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          target_claim: { type: 'string' },
          independent_confirmation: { type: 'string' },
        },
        required: ['target_claim', 'independent_confirmation'],
      },
    },
    new_findings: { type: 'array', items: FINDING_ITEM },
    reviewer_note: { type: 'string' },
  },
  required: ['corrections', 'corroborations', 'new_findings', 'reviewer_note'],
}

const MASTER_SCHEMA = {
  type: 'object',
  properties: {
    target: { type: 'string' },
    claims: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          text: { type: 'string' },
          category: { type: 'string' },
          provenance: { type: 'string', enum: ['✓✓', '✓', '⊕', '■'] },
          note: { type: 'string', description: 'why it has this tag' },
        },
        required: ['id', 'text', 'category', 'provenance', 'note'],
      },
    },
    open_questions: { type: 'array', items: { type: 'string' } },
    round_summary: { type: 'string' },
  },
  required: ['target', 'claims', 'open_questions', 'round_summary'],
}

const target = (args && args.target) || 'UNSPECIFIED TARGET'
const context = (args && args.context) || ''

const PROVENANCE_RULES = `Provenance tags (use exactly these symbols): "✓✓" = both agents independently corroborated it, "✓" = only one agent found it and it is not yet corroborated, "⊕" = ambiguous / judgment call / needs Peter's business context to interpret, "■" = the two agents' findings conflict or the claim looks shaky/unverifiable. Never invent a source. If you cannot verify something, say so and tag it to look more solid than it is.`

log(`Twin Crucible engagement-engine starting on target: ${target}`)

phase('Independent Research')
const [researchA, researchB] = await parallel([
  () => agent(
    `You are Research Agent "Prime" in a Twin Crucible dual-agent research pipeline for satchell.ai (Peter Satchell's AI consultancy). You do NOT see the other agent's work — research independently.
TARGET: ${target}
CONTEXT FROM PETER: ${context || 'none provided'}
Your methodology: work like a rigorous competitive/sales-intelligence analyst. Use web search. Research: what the target does, size/scale, funding or financial signals if public, leadership/decision-makers, recent news, technology stack signals, publicly stated or inferable pain points, competitors, and any signals of budget or buying intent for AI/IT services. Cite a real source or evidence trail for every claim. Mark confidence honestly — do not invent facts, and if something can't be verified, say so and mark it low confidence rather than presenting it as solid.
Return your findings per the schema.`,
    { schema: RESEARCH_SCHEMA, label: 'Prime: independent research', phase: 'Independent Research', effort: 'medium' }
  ),
  () => agent(
    `You are Research Agent "Counter" in a Twin Crucible dual-agent research pipeline for satchell.ai (Peter Satchell's AI consultancy). You do NOT see the other agent's work — research independently.
TARGET: ${target}
CONTEXT FROM PETER: ${context || 'none provided'}
Your methodology is deliberately different from a standard analyst: be skeptical and adversarial from the start. Actively hunt for what a surface-level search would miss or get wrong — negative signals (complaints, reviews, BBB, legal/regulatory issues, layoffs, leadership turnover, financial distress), and verify claims against primary sources rather than trusting the first summary you find. Explicitly look for the bear case: reasons this prospect might be a bad fit, a slow payer, or not actually ready to buy. Also independently cover the same fundamentals any analyst would (business, leadership, pain points, tech signals, competitors) but always through this skeptical lens. Use web search. Cite a real source or evidence trail for every claim, and mark confidence honestly.
Return your findings per the schema.`,
    { schema: RESEARCH_SCHEMA, label: 'Counter: independent research', phase: 'Independent Research', effort: 'medium' }
  ),
])

log(`Prime found ${researchA.findings.length} claims; Counter found ${researchB.findings.length} claims. Merging initial master.`)

phase('Initial Merge')
let master = await agent(
  `You are the Twin Crucible Master Editor. Merge two INDEPENDENT research drafts on "${target}" into one master dossier of atomic, individually-tagged claims. The two agents did not see each other's work, so overlap (or lack of it) is meaningful signal, not noise. ${PROVENANCE_RULES}
Do not discard anything either agent found, but be honest about disagreement — if the two drafts conflict, keep both sides visible in the claim text and tag it "■" rather than silently picking one.
PRIME DRAFT: ${JSON.stringify(researchA)}
COUNTER DRAFT: ${JSON.stringify(researchB)}
Return the master per schema. round_summary should describe this initial merge (how much overlap there was, what's already solid vs. shaky).`,
  { schema: MASTER_SCHEMA, label: 'Merge v0', phase: 'Initial Merge', effort: 'high' }
)

log(`Initial master: ${master.claims.length} claims, ${master.open_questions.length} open questions.`)

phase('Red-Team Rounds')
const roundLogs = []
for (let i = 1; i <= 5; i++) {
  log(`Starting red-team round ${i}/5`)
  const [critiqueA, critiqueB] = await parallel([
    () => agent(
      `Red-team round ${i} of 5. You are Research Agent "Prime". Adversarially review the CURRENT MASTER DOSSORY below — including claims your counterpart "Counter" contributed and anything added in a prior round. Your job is to find what's wrong, unverified, overreaching, stale, or missing. Do NOT rubber-stamp anything, including your own earlier work. Do independent follow-up research/verification via web search where it would actually change a claim's confidence. Surface any genuinely new, relevant findings too. ${PROVENANCE_RULES}
TARGET: ${target}
CURRENT MASTER: ${JSON.stringify(master)}
Return per schema.`,
      { schema: CRITIQUE_SCHEMA, label: `Prime critique R${i}`, phase: 'Red-Team Rounds', effort: 'high' }
    ),
    () => agent(
      `Red-team round ${i} of 5. You are Research Agent "Counter". Adversarially review the CURRENT MASTER DOSSIER below — including claims your counterpart "Prime" contributed and anything added in a prior round. Your job is to find what's wrong, unverified, overreaching, stale, or missing. Do NOT rubber-stamp anything, including your own earlier work. Do independent follow-up research/verification via web search where it would actually change a claim's confidence. Surface any genuinely new, relevant findings too. ${PROVENANCE_RULES}
TARGET: ${target}
CURRENT MASTER: ${JSON.stringify(master)}
Return per schema.`,
      { schema: CRITIQUE_SCHEMA, label: `Counter critique R${i}`, phase: 'Red-Team Rounds', effort: 'high' }
    ),
  ])

  master = await agent(
    `You are the Twin Crucible Master Editor, round ${i} of 5. Update the master dossier using both critiques below. Resolve what can genuinely be resolved this round (e.g. a "■" becomes "✓✓" only if independently corroborated this round; otherwise it stays flagged). Fold in real new findings as new claims with honest provenance. Do not upgrade a claim's tag without a concrete reason recorded in its note — this is an audit trail, not a popularity contest. ${PROVENANCE_RULES}
PRIOR MASTER: ${JSON.stringify(master)}
PRIME CRITIQUE: ${JSON.stringify(critiqueA)}
COUNTER CRITIQUE: ${JSON.stringify(critiqueB)}
Return per schema. round_summary must state exactly what changed this round (claims resolved, claims still flagged, new claims added).`,
    { schema: MASTER_SCHEMA, label: `Merge R${i}`, phase: 'Red-Team Rounds', effort: 'high' }
  )

  roundLogs.push({ round: i, summary: master.round_summary, claim_count: master.claims.length, open_question_count: master.open_questions.length })
  log(`Round ${i} done: ${master.claims.length} claims, ${master.open_questions.length} open questions.`)
}

phase('Final Packaging')
const final = await agent(
  `Compile the final Twin Crucible arbitration package for Peter Satchell. He is the human-in-the-loop and makes every final call — nothing here gets sent or acted on without him. Given the final master dossier and the round-by-round process log, produce, in prose (headers allowed, no bullet-point-heavy formatting, minimal markdown symbols):
1. An executive summary (3-5 sentences) that is directly sales/pitch-actionable for a satchell.ai engagement with this prospect.
2. The full claims list, organized by category, with each claim's provenance tag and a one-line note on confidence.
3. A short, explicit "ARBITRATE THESE" section listing every "⊕" and "■" claim as a direct question for Peter to resolve himself.
4. A one-paragraph suggested opening angle for the conversation/pitch, clearly labeled as a suggestion Peter should sanity-check, not a script.
FINAL MASTER: ${JSON.stringify(master)}
PROCESS LOG: ${JSON.stringify(roundLogs)}`,
  { label: 'Final packaging', phase: 'Final Packaging', effort: 'high' }
)

return { target, final, master, roundLogs }
