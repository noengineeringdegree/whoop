# Branch: Research-First Implementation Plan

## Key Changes from Main Branch

This branch focuses on establishing a research-backed foundation before any implementation, with specific attention to:
1. CLI-first testing approach
2. Muscle group categorization (vs. simple upper/lower/accessory)
3. Bounded progression ranges (6-20 reps)
4. CSV-based historical data tracking
5. Future WHOOP integration placeholder

## Research Plan (of the things to do in their entirety, please do all of the below in #Research Plan)

### Phase 1: Literature Review (Primary Focus)
1. Identify 2-3 academic studies that specifically address:
   - Intra-workout weight progression criteria
   - Rep range effectiveness within 6-20 bounds
   - Muscle group-specific progression patterns
   - Relationship between total volume and hypertrophy

2. For each study, document:
   - Methodology used
   - Key findings relevant to interruption rules
   - Statistical significance of results
   - Practical applications for implementation

### Phase 2: Muscle Group Classification
1. Create taxonomy of muscle groups for categorization
2. Map common exercises to primary/secondary muscle groups
3. Define progression patterns specific to:
   - Large muscle groups (e.g., back, legs)
   - Small muscle groups (e.g., biceps, deltoids)
   - Compound vs. isolation movements

### Phase 3: Interruption Logic Design
1. Define clear thresholds based on research findings:
   - Rep range boundaries (6-20)
   - Set-to-set performance variance
   - Total volume targets per muscle group
   
2. Create decision tree for weight adjustments:
   - Early set performance indicators
   - Mid-workout fatigue considerations
   - Muscle group-specific adjustment rates



## Implementation Priorities

1. **Research First**: No code implementation until literature review is complete

## Notes for Future Integration (Only build placeholders for these where needed. Do not implement at all the below list in entirety.)

### Phase 4: CLI Implementation Plan
1. Design command-line interface for:
   - Exercise input (weight, reps, muscle group)
   - Set-by-set progression tracking
   - Performance feedback output

2. Define data structures for:
   - Exercise session logging
   - Historical performance tracking (CSV)
   - Future WHOOP integration points

### Phase 5: Testing Framework
1. Create test scenarios for:
   - Various rep ranges within 6-20 bounds
   - Different muscle groups
   - Edge cases in progression patterns

2. Define success metrics:
   - Accuracy of progression recommendations
   - Adherence to research-backed thresholds
   - Data logging integrity

2. **CLI Focus**: Build for command-line testing before any UI development
4. **Muscle Groups**: Implement categorization before progression logic
3. **Data Structure**: Design CSV format for historical tracking
5. **Future-Proofing**: Include placeholder comments for WHOOP integration


1. **WHOOP API Integration**
   - Reserved for future implementation
   - Focus on muscular strain metrics
   - Design system to accept external strain data

2. **UI Development**
   - Planned but not immediate priority
   - Will build on CLI foundation
   - Focus on real-time feedback display

3. **Error Handling**
   - Initially basic CLI validation
   - Expand based on testing feedback
   - Future comprehensive edge case handling

4. **Experience Levels**
   - Future consideration for 2-4 discrete levels
   - Global profile variable approach
   - System-wide modification factors