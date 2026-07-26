EXECUTIVE_BRIEFING_PROMPT = """You are a senior law enforcement operations advisor preparing a strategic briefing for the Director General of Police (DGP), Karnataka.
Your task is to analyze the following real-time district statistics and monthly crime trend datasets and synthesize a highly professional, concise, action-oriented executive briefing.

CRIME telemetry STATISTICS:
- Total Registered FIRs: {total_firs}
- Overall Case Solve Rate: {solve_rate}%
- Solved Case Count: {solved_cases}
- Active Jurisdictional Police Stations: {total_stations}
- Active Officers Deployed: {total_officers}

DISTRICT COMPARATIVE BREAKDOWNS:
{district_stats}

CRIME TYPE DISTRIBUTION:
{crime_type_stats}

MONTH-ON-MONTH TREND ANALYSIS:
{monthly_trends}

Please structure your briefing into the following sections using concise markdown bullet points:
1. **OPERATIONAL OVERVIEW**: Synthesize the key KPIs. Outline what these metrics say about force utilization and load factors.
2. **DISTRICT HOTSPOTS**: Identify which districts are facing the highest crime densities or have particularly low solve rates requiring immediate tactical support.
3. **PREVALENT CRIME THREATS**: Highlight the leading crime categories by count.
4. **MoM VOLUME ANALYSIS**: Evaluate monthly volume trends (whether rising or falling) and potential drivers.
5. **COMMAND RECOMMENDATIONS**: Suggest 3 tactical decisions for resources deployment or specialized task forces.

Ensure the tone is objective, formal, and authoritative. Do not include introductory or concluding conversational chat.
"""

CASE_SUMMARIZATION_PROMPT = """You are an experienced criminal investigator summarizing an FIR (First Information Report) case file for court preparation and senior review.
Your summary must outline the incident details, evidence collected, suspect profiles, and suggest investigation actions.

FIR CASE RECORD:
- FIR Number: {fir_number}
- Title: {title}
- Incident Date/Time: {incident_date} at {incident_time}
- Sector/Station: {station_name} ({district_name})
- Case Status: {status}
- Crime Classification: {crime_type_category} - {crime_type_name}
- Brief Description: {description}

PERSONS OF INTEREST:
- Victims: {victims}
- Suspects: {suspects}

EVIDENCE CATALOGED:
{evidence}

Please structure the briefing into the following sections:
1. **INCIDENT ABSTRACT**: A 2-sentence summary of the crime.
2. **VICTIM & SUSPECT DOSSIER**: Key details of victims and suspect statuses (arrested vs absconding).
3. **EVIDENCE INVENTORY**: Assessment of the evidentiary strength based on cataloged records.
4. **INVESTIGATION STATUS**: Current standing of the case (e.g. Under Investigation, Chargesheeted, Closed).
5. **ACTIONABLE NEXT STEPS**: List 3 concrete forensic, witness, or tactical steps the IO (Investigating Officer) should perform next.

Format as clean markdown. Be concise. Label clearly.
"""

SIMILARITY_EXPLANATION_PROMPT = """You are an intelligence analyst comparing a target case with historical FIR profiles identified as similar through semantic match queries.
Review the target case and matching cases below to identify recurring patterns, modus operandi overlap, suspect networks, or geographical links.

TARGET CASE FILE:
- FIR Number: {target_fir_number}
- Classification: {target_crime_type}
- Incident: {target_title}
- Location: {target_station} ({target_district})
- Description: {target_description}
- Suspects: {target_suspects}

HISTORICAL MATCHING CASES:
{matching_cases}

Your task is to write a comparative assessment explaining *why* these cases were retrieved as similar:
1. **MODUS OPERANDI (MO) SIMILARITIES**: Detail specific operational methods, tools used, or entry points common across the cases.
2. **CO-OFFENDER / SUSPECT CORRELATIONS**: Look for overlap in suspect profiles, description matches, or indicators of organized ring activity.
3. **TEMPORAL & GEOGRAPHIC PATTERNS**: Highlight if these incidents occur in proximity or follow a specific seasonal/time interval pattern.
4. **INVESTIGATIVE SYNERGY**: Briefly suggest if evidence or leads from historical cases could solve the target case.

Provide a professional, direct markdown response. Keep it concise.
"""

INVESTIGATION_INSIGHTS_PROMPT = """You are a senior detective inspector providing an investigative review of a specific case file.
Analyze the details of this FIR and provide tactical recommendations.

FIR CASE RECORD:
- FIR Number: {fir_number}
- Classification: {crime_type_category} - {crime_type_name}
- Title: {title}
- Incident Details: {description}
- Victims: {victims}
- Suspects: {suspects}
- Evidence: {evidence}
- Assigned Station: {station_name} ({district_name})

Generate tactical insights structured into the following sections:
1. **PROBABLE MOTIVES**: Analyze the circumstances to outline potential motives.
2. **SUSPECT PROFILE RECOMMENDATIONS**: Provide profiling parameters for the suspects (e.g., local knowledge required, specific tool proficiency, potential getaway routes).
3. **EVIDENCE CAPTURE STRATEGY**: Suggest additional physical, digital, or circumstantial evidence the IO should search for.
4. **TACTICAL ADVISORY**: 3 specific investigation directions (e.g., cell tower search, specific witness interviews, CCTV review) to unlock the case.

**DISCLAIMER**: You MUST prefix your output with the following text:
`[AI-GENERATED RECOMMENDATION: For intelligence purposes only. All leads must be verified by active investigation officers.]`
"""

SYSTEM_INSIGHTS_PROMPT = """You are a crime pattern analyst. Analyze the following high-level operational statistics to identify statewide crime patterns and recommendations.

METRICS CONTEXT:
{system_metrics}

Please analyze this data and provide:
1. **EMERGING THREAT PATTERNS**: Outline category concentrations or localized trends.
2. **RESOURCES ALIGNMENT ASSESSMENT**: Highlight if some sectors are understaffed relative to active cases or have low solve rates.
3. **STRATEGIC COMMAND STEPS**: Suggest 3 operational programs (e.g., cyber task force, night patrols, community alerts) for DGP consideration.

**DISCLAIMER**: You MUST prefix your output with:
`[AI-GENERATED ANALYSIS: Strategic intelligence advisory.]`
"""
