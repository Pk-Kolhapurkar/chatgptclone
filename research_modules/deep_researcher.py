"""Core Deep Research functionality."""

import json
import os
from groq import Groq
from ddgs import DDGS
from .config import MODEL, MODEL_MINI, DEVELOPER_MESSAGE


class DeepResearcher:
    """Main class for conducting deep research using Groq's API."""

    def __init__(self):
        """Initialize the DeepResearcher with Groq client."""
        self.client = Groq(api_key=os.getenv('GROQ_API_KEY'))
        self.search_client = DDGS()
    
    def generate_clarifying_questions(self, topic):
        """Generate 5 clarifying questions about the research topic.

        Args:
            topic (str): The research topic

        Returns:
            list: List of clarifying questions
        """
        prompt_to_clarify = f"""
        Ask 5 numbered clarifying questions to the user about the topic: {topic}.
        The goal of the questions is to understand the intended purpose of the research.
        Reply only with the questions, numbered 1-5.
        """

        clarify_response = self.client.chat.completions.create(
            model=MODEL_MINI,
            messages=[
                {"role": "system", "content": DEVELOPER_MESSAGE},
                {"role": "user", "content": prompt_to_clarify}
            ],
            temperature=0.7,
            max_tokens=500
        )

        questions_text = clarify_response.choices[0].message.content
        questions = [q.strip() for q in questions_text.split('\n') if q.strip()]

        return questions
    
    def generate_research_plan(self, topic, questions, answers):
        """Generate research goal and queries based on user answers.

        Args:
            topic (str): The research topic
            questions (list): List of clarifying questions
            answers (list): List of user answers

        Returns:
            tuple: (goal, queries) where goal is string and queries is list
        """
        prompt_goals = f"""Based on these user answers:
Questions: {questions}
Answers: {answers}

Create a research goal and 5 search queries for: {topic}

Respond with ONLY valid JSON (no markdown, no extra text):
{{"goal": "one clear sentence about the research goal", "queries": ["query1", "query2", "query3", "query4", "query5"]}}"""

        goal_and_queries_response = self.client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": DEVELOPER_MESSAGE},
                {"role": "user", "content": prompt_goals}
            ],
            temperature=0.3,
            max_tokens=600
        )

        response_text = goal_and_queries_response.choices[0].message.content

        # Extract JSON from response (handles markdown code blocks)
        import re
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            try:
                plan = json.loads(json_match.group())
                return plan["goal"], plan["queries"]
            except (json.JSONDecodeError, KeyError):
                # If parsing still fails, raise error
                raise ValueError(f"Could not parse response: {response_text}")
        else:
            raise ValueError(f"No JSON found in response: {response_text}")
    
    def perform_web_search(self, query, max_results=5):
        """Execute a web search using DuckDuckGo.

        Args:
            query (str): The search query
            max_results (int): Maximum number of results to return

        Returns:
            list: List of search results with titles, snippets, and links
        """
        try:
            results = self.search_client.text(
                query,
                max_results=max_results,
                backend='lite'
            )
            return results
        except Exception as e:
            print(f"Search error: {e}")
            return []

    def run_search(self, query):
        """Execute a single web search query and summarize results.

        Args:
            query (str): The search query

        Returns:
            dict: Search result with query and research_output
        """
        # Perform web search using DuckDuckGo
        search_results = self.perform_web_search(query, max_results=5)

        # Format search results into a prompt
        search_context = "Search Results:\n"
        if search_results:
            for i, result in enumerate(search_results, 1):
                search_context += f"\n{i}. Title: {result.get('title', 'N/A')}\n"
                search_context += f"   URL: {result.get('href', 'N/A')}\n"
                search_context += f"   Snippet: {result.get('body', 'N/A')[:200]}\n"
        else:
            search_context += "No results found"

        # Use Groq to synthesize search results into research output
        synthesis_prompt = f"""
        Based on the following search results for query "{query}", provide a comprehensive summary of the key findings:

        {search_context}

        Please synthesize this information into a coherent research summary focusing on the most relevant findings.
        """

        synthesis_response = self.client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": DEVELOPER_MESSAGE},
                {"role": "user", "content": synthesis_prompt}
            ],
            temperature=0.7,
            max_tokens=1200
        )

        research_output = synthesis_response.choices[0].message.content

        return {
            "query": query,
            "research_output": research_output,
            "raw_results": search_results
        }
    
    def evaluate_research_completeness(self, goal, collected_data):
        """Evaluate if collected research data satisfies the research goal.

        Args:
            goal (str): The research goal
            collected_data (list): List of collected research data

        Returns:
            bool: True if research is complete, False otherwise
        """
        # Prepare data summary for evaluation
        data_summary = "\n".join([
            f"Query: {item.get('query', 'N/A')}\nSummary: {item.get('research_output', 'N/A')[:300]}..."
            for item in collected_data
        ])

        review_prompt = f"""
        Research Goal: {goal}

        Collected Information:
        {data_summary}

        Does this information fully satisfy the research goal? Answer with only "Yes" or "No".
        """

        review_response = self.client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": DEVELOPER_MESSAGE},
                {"role": "user", "content": review_prompt}
            ],
            temperature=0.3,
            max_tokens=50
        )

        return "yes" in review_response.choices[0].message.content.lower()
    
    def generate_additional_queries(self, goal, collected_data, previous_response_id=None):
        """Generate additional search queries if research is incomplete.

        Args:
            goal (str): The research goal
            collected_data (list): Current collected research data
            previous_response_id (str): Previous response ID for context (not used with Groq)

        Returns:
            list: List of additional search queries
        """
        # Prepare data summary
        data_summary = "\n".join([
            f"- {item.get('query', 'N/A')}: {item.get('research_output', 'N/A')[:150]}..."
            for item in collected_data
        ])

        more_searches_prompt = f"""Goal: {goal}

Current research:
{data_summary}

Generate 5 new search queries to better meet the goal.

Respond with ONLY a JSON array (no markdown, no extra text):
["query1", "query2", "query3", "query4", "query5"]"""

        more_searches_response = self.client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": DEVELOPER_MESSAGE},
                {"role": "user", "content": more_searches_prompt}
            ],
            temperature=0.3,
            max_tokens=400
        )

        # Parse the response to extract queries
        response_text = more_searches_response.choices[0].message.content
        # Find JSON array in response
        import re
        json_match = re.search(r'\[.*?\]', response_text, re.DOTALL)
        if json_match:
            try:
                queries = json.loads(json_match.group())
                return queries if isinstance(queries, list) else []
            except (json.JSONDecodeError, ValueError):
                return []
        else:
            # Fallback: return empty list if parsing fails
            return []
    
    def conduct_research(self, goal, initial_queries, progress_callback=None):
        """Conduct comprehensive research until the goal is satisfied.

        Args:
            goal (str): The research goal
            initial_queries (list): Initial search queries
            progress_callback (callable): Optional callback for progress updates

        Returns:
            list: Complete collected research data
        """
        collected = []
        queries = initial_queries
        iteration = 0
        max_iterations = 3  # Prevent infinite loops

        while iteration < max_iterations:
            # Run searches for current queries
            for i, query in enumerate(queries):
                if progress_callback:
                    progress_callback(
                        len(collected) + i + 1,
                        len(queries) * (iteration + 1),
                        f"Searching: {query[:50]}..."
                    )

                search_result = self.run_search(query)
                collected.append(search_result)

            # Check if we have enough information
            if self.evaluate_research_completeness(goal, collected):
                break

            # Generate additional queries if needed
            try:
                queries = self.generate_additional_queries(goal, collected)
                if not queries:  # If no queries generated, stop
                    break
                iteration += 1
            except (json.JSONDecodeError, KeyError, ValueError):
                # If we can't generate more queries, stop the loop
                break

        return collected
    
    def generate_final_report(self, goal, collected_data):
        """Generate the final comprehensive research report.

        Args:
            goal (str): The research goal
            collected_data (list): All collected research data

        Returns:
            str: The final research report in markdown format
        """
        # Prepare data for report
        data_context = "\n".join([
            f"Finding {i+1}: {item.get('research_output', '')}"
            for i, item in enumerate(collected_data)
        ])

        report_prompt = f"""
        Write a complete and detailed research report about the goal: {goal}.

        Based on the following research findings:
        {data_context}

        Create a comprehensive, well-structured report with:
        1. Executive Summary
        2. Introduction
        3. Main Findings
        4. Analysis
        5. Conclusions
        6. Recommendations

        Use markdown formatting with proper headers, lists, and emphasis.
        Cite sources where available and provide a reference section.
        """

        report_response = self.client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": DEVELOPER_MESSAGE},
                {"role": "user", "content": report_prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )

        return report_response.choices[0].message.content
