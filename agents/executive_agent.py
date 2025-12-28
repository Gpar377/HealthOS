"""Executive Agent for meta-level decision-making - PRODUCTION VERSION."""
from typing import Dict, Any, List
from .base_agent import BaseAgent, AgentMessage
import google.generativeai as genai
import logging

logger = logging.getLogger("HealthOS.ExecutiveAgent")

class ExecutiveAgent(BaseAgent):
    """Meta-agent responsible for orchestrating all other agents and resolving conflicts."""
    
    def __init__(self, llm=None):
        super().__init__(name="ExecutiveAgent", role="Orchestration & Conflict Resolution", llm=llm)
        self.priority_weights = {
            "health_impact": 0.4,
            "user_preference": 0.3,
            "urgency": 0.2,
            "feasibility": 0.1
        }
        logger.info(f"{self.name} initialized with LLM: {llm is not None}")
    
    def orchestrate(self, recommendations: List[Dict[str, Any]], 
                   user_context: Dict[str, Any]) -> Dict[str, Any]:
        """Orchestrate multiple agent recommendations and make final decision."""
        
        logger.info(f"{self.name}: Orchestrating {len(recommendations)} agent recommendations")
        
        # Detect conflicts
        conflicts = self._detect_conflicts(recommendations, user_context)
        logger.info(f"{self.name}: Detected {len(conflicts)} conflict(s)")
        
        if conflicts:
            # Resolve conflicts with LLM meta-reasoning
            final_decision = self._resolve_conflicts_with_reasoning(
                recommendations, conflicts, user_context
            )
        else:
            # No conflicts - aggregate recommendations
            final_decision = self._aggregate_recommendations(recommendations)
        
        # Generate executive summary
        final_decision["executive_summary"] = self._generate_summary(
            final_decision, recommendations, conflicts, user_context
        )
        
        logger.info(f"{self.name}: Final decision made - {final_decision['decision_type']}")
        
        return final_decision
    
    def _detect_conflicts(self, recommendations: List[Dict], 
                         user_context: Dict) -> List[Dict]:
        """Detect conflicts between agent recommendations."""
        
        conflicts = []
        available_time = user_context.get("time_available", 60)
        
        # Time conflict detection
        total_time_needed = sum(
            rec.get("time_required", 0) for rec in recommendations
        )
        
        if total_time_needed > available_time:
            conflicts.append({
                "type": "time_constraint",
                "required": total_time_needed,
                "available": available_time,
                "affected_agents": [rec["agent"] for rec in recommendations]
            })
            logger.debug(f"Time conflict: {total_time_needed}min needed, {available_time}min available")
        
        # Override conflict detection
        override_agents = [rec for rec in recommendations 
                          if rec.get("override_other_agents", False)]
        
        if override_agents:
            for override_rec in override_agents:
                other_recs = [r for r in recommendations if r["agent"] != override_rec["agent"]]
                if other_recs:
                    conflicts.append({
                        "type": "override_conflict",
                        "overriding_agent": override_rec["agent"],
                        "overridden_agents": [r["agent"] for r in other_recs],
                        "reason": override_rec.get("reasoning", "Priority override"),
                        "priority": override_rec.get("priority", 10)
                    })
                    logger.debug(f"Override conflict: {override_rec['agent']} forcing decision")
        
        return conflicts
    
    def _resolve_conflicts_with_reasoning(self, recommendations: List[Dict], 
                                         conflicts: List[Dict], 
                                         user_context: Dict) -> Dict:
        """Resolve conflicts using LLM meta-reasoning."""
        
        resolution = {
            "decision_type": "conflict_resolution",
            "conflicts_detected": len(conflicts),
            "conflicts": conflicts,
            "resolutions": []
        }
        
        # Use LLM for sophisticated conflict resolution
        if self.llm:
            logger.info(f"{self.name}: Using LLM for conflict resolution")
            
            prompt = self._build_conflict_resolution_prompt(
                recommendations, conflicts, user_context
            )
            
            try:
                response = self.llm.generate_content(prompt)
                llm_decision = self._parse_llm_decision(response.text, recommendations)
                
                resolution["resolutions"].append({
                    "method": "llm_meta_reasoning",
                    "decision": llm_decision,
                    "reasoning": response.text.strip()
                })
                
                resolution["final_recommendation"] = llm_decision
                logger.info(f"{self.name}: LLM resolution successful")
                
                return resolution
                
            except Exception as e:
                logger.warning(f"{self.name}: LLM resolution failed: {e}. Using rule-based fallback.")
        
        # Fallback: Rule-based conflict resolution
        logger.info(f"{self.name}: Using rule-based conflict resolution")
        
        for conflict in conflicts:
            if conflict["type"] == "override_conflict":
                # Handle override with detailed reasoning
                overriding_agent = conflict["overriding_agent"]
                overriding_rec = next(r for r in recommendations if r["agent"] == overriding_agent)
                
                # Build trade-off analysis
                trade_offs = self._analyze_trade_offs(overriding_rec, recommendations)
                
                resolution["resolutions"].append({
                    "conflict_type": "override",
                    "winner": overriding_agent,
                    "decision": overriding_rec,
                    "reasoning": f"{overriding_agent} has critical priority ({overriding_rec.get('priority')}/10). {overriding_rec.get('reasoning', '')}",
                    "trade_offs": trade_offs
                })
                
                resolution["final_recommendation"] = overriding_rec
                
            elif conflict["type"] == "time_constraint":
                # Prioritize based on scores with detailed analysis
                scored_recs = self._score_recommendations(recommendations, user_context)
                top_rec = max(scored_recs, key=lambda x: x["priority_score"])
                
                resolution["resolutions"].append({
                    "conflict_type": "time_constraint",
                    "winner": top_rec["agent"],
                    "decision": top_rec,
                    "reasoning": f"Highest priority score: {top_rec['priority_score']:.2f}. {top_rec.get('reasoning', '')}",
                    "alternatives_considered": [
                        {"agent": r["agent"], "score": r["priority_score"]} 
                        for r in scored_recs
                    ]
                })
                
                resolution["final_recommendation"] = top_rec
        
        return resolution
    
    def _build_conflict_resolution_prompt(self, recommendations: List[Dict], 
                                         conflicts: List[Dict], 
                                         user_context: Dict) -> str:
        """Build sophisticated prompt for LLM conflict resolution."""
        
        prompt = f"""As an executive health coordinator, resolve these conflicting recommendations using meta-reasoning.

USER CONTEXT:
- Sleep: {user_context.get('sleep_hours')}h (debt: {user_context.get('sleep_debt', 0)}h)
- Stress: {user_context.get('stress_level')}/100
- Time Available: {user_context.get('time_available')} minutes
- Goals: {user_context.get('goal')}
- Recent Activity: {user_context.get('recent_workouts')} workouts/week

AGENT RECOMMENDATIONS:
"""
        
        for i, rec in enumerate(recommendations, 1):
            prompt += f"\n{i}. {rec['agent']} (Priority: {rec.get('priority')}/10):\n"
            prompt += f"   - Type: {rec.get('recommendation_type')}\n"
            prompt += f"   - Time: {rec.get('time_required')} min\n"
            prompt += f"   - Reasoning: {rec.get('reasoning', 'N/A')[:150]}\n"
        
        prompt += f"\nCONFLICTS DETECTED: {len(conflicts)}\n"
        for conflict in conflicts:
            prompt += f"- {conflict['type']}: {conflict.get('reason', 'Resource conflict')}\n"
        
        prompt += """
ANALYZE AND DECIDE:
1. What is the user's most critical need right now?
2. Which recommendation best serves long-term health?
3. What are the trade-offs of each option?
4. What is the optimal decision and why?

Provide your decision in this format:
SELECTED: [Agent name]
REASONING: [2-3 sentences explaining why]
TRADE-OFFS: [What we're sacrificing and why it's worth it]
"""
        
        return prompt
    
    def _parse_llm_decision(self, llm_response: str, recommendations: List[Dict]) -> Dict:
        """Parse LLM response to extract decision."""
        
        # Simple parsing - look for agent name in response
        for rec in recommendations:
            if rec["agent"] in llm_response:
                return rec
        
        # Fallback: return highest priority
        return max(recommendations, key=lambda x: x.get("priority", 0))
    
    def _analyze_trade_offs(self, selected_rec: Dict, all_recs: List[Dict]) -> Dict:
        """Analyze what we're gaining and sacrificing."""
        
        sacrificed = [r for r in all_recs if r["agent"] != selected_rec["agent"]]
        
        return {
            "gaining": f"{selected_rec['agent']} recommendation: {selected_rec.get('recommendation_type')}",
            "sacrificing": [f"{r['agent']}: {r.get('recommendation_type')}" for r in sacrificed],
            "justification": f"Priority {selected_rec.get('priority')}/10 outweighs alternatives"
        }
    
    def _score_recommendations(self, recommendations: List[Dict], 
                              user_context: Dict) -> List[Dict]:
        """Score recommendations based on multiple factors."""
        
        scored = []
        for rec in recommendations:
            health_impact = rec.get("priority", 5) / 10
            urgency = 1.0 if rec.get("override_other_agents", False) else 0.5
            feasibility = 1.0 if rec.get("time_required", 60) <= user_context.get("time_available", 60) else 0.3
            
            priority_score = (
                health_impact * self.priority_weights["health_impact"] +
                urgency * self.priority_weights["urgency"] +
                feasibility * self.priority_weights["feasibility"] +
                0.5 * self.priority_weights["user_preference"]
            )
            
            rec_copy = rec.copy()
            rec_copy["priority_score"] = priority_score
            scored.append(rec_copy)
        
        return scored
    
    def _aggregate_recommendations(self, recommendations: List[Dict]) -> Dict:
        """Aggregate recommendations when no conflicts exist."""
        
        return {
            "decision_type": "aggregated",
            "conflicts_detected": 0,
            "recommendations": recommendations,
            "final_recommendation": {
                "type": "combined",
                "actions": recommendations
            }
        }
    
    def _generate_summary(self, decision: Dict, recommendations: List[Dict], 
                         conflicts: List[Dict], user_context: Dict) -> str:
        """Generate executive summary of the decision."""
        
        if self.llm:
            prompt = f"""As an executive health coordinator, provide a brief summary:

Recommendations Received: {len(recommendations)}
{self._format_recommendations(recommendations)}

Conflicts: {len(conflicts)}
{self._format_conflicts(conflicts) if conflicts else 'None'}

Final Decision: {decision.get('decision_type')}
Selected: {decision.get('final_recommendation', {}).get('agent', 'Combined')}

User Context: Sleep {user_context.get('sleep_hours')}h, Stress {user_context.get('stress_level')}/100

Provide clear, concise summary (2-3 sentences) explaining the final decision."""
            
            try:
                response = self.llm.generate_content(prompt)
                return response.text.strip()
            except Exception as e:
                logger.warning(f"{self.name}: Summary generation failed: {e}")
        
        # Fallback summary
        if conflicts:
            return f"Resolved {len(conflicts)} conflict(s). Prioritizing {decision.get('final_recommendation', {}).get('agent', 'optimal')} recommendation based on current health status and critical needs."
        else:
            return f"All {len(recommendations)} agent recommendations are compatible. Proceeding with integrated approach across all health domains."
    
    def _format_recommendations(self, recommendations: List[Dict]) -> str:
        """Format recommendations for LLM prompt."""
        return "\n".join([
            f"- {rec['agent']}: {rec.get('recommendation_type', 'action')} (priority: {rec.get('priority', 5)}/10)"
            for rec in recommendations
        ])
    
    def _format_conflicts(self, conflicts: List[Dict]) -> str:
        """Format conflicts for LLM prompt."""
        return "\n".join([
            f"- {conf['type']}: {conf.get('reason', 'Resource conflict')}"
            for conf in conflicts
        ])
    
    def create_decision_message(self, decision: Dict) -> AgentMessage:
        """Create broadcast message with final decision."""
        
        return AgentMessage(
            sender=self.name,
            recipient="broadcast",
            msg_type="decision",
            content=decision,
            priority=10
        )
