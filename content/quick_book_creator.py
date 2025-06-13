import time
from collections import defaultdict
from gemini_client import GeminiAPIClient
import google.api_core.exceptions # Import the specific exception for API errors

class Quick_Book_Creator:
    def __init__(self):
        self.client = GeminiAPIClient()
        if self.client.is_ready():
            print("Gemini API client is ready for Quick_Book_Creator.")
        else:
            print(f"Quick_Book_Creator: API Client not ready: {self.client.get_error_message()}")

    def explain(self, topic, term):
        request = f"Explain the term {term} in the context of {topic} as an expert in the area of {topic}."
        response = ""
        
        try:
            response = self.client.generate_content(request)
        except Exception as e:
            print(f"Error generating explanation for '{term}' in '{topic}': {e}")
            response = f"Error explaining '{term}' in '{topic}': {e}"
        return response

    def get_pillars(self, current_topic: str, topic_lineage_string: str, base: int = 10):
        request = f"Return the {base} most important specific specialist terms used in relation to these topics {topic_lineage_string} ; no text except the terms in comma separated format without next lines or spaces."
        response = ""
        
        # DEBUG: Print right before the API call to confirm execution reaches here
        print(f"DEBUG: Calling Gemini API for topic: '{current_topic}' with request: '{request[:80]}...'") 
        
        try:
            # The generate_content method in GeminiAPIClient already handles retries and timeouts
            response = self.client.generate_content(request)
            
            # Explicitly check if generate_content returned an error string
            if "API Call Error:" in response:
                print(f"DEBUG: Gemini client returned an error string: {response}")
                # Raise an exception to be caught by the calling method (pillar_queue)
                raise Exception(f"Gemini content generation failed: {response}")
        except Exception as e:
            # This catches exceptions raised by self.client.generate_content OR the raise above
            print(f"DEBUG: Error getting pillars for '{current_topic}' with lineage '{topic_lineage_string}': {e}")
            return [] # Return empty list on error for this problematic pillar
        
        print(f"DEBUG: Raw response for '{current_topic}': '{response}'") # Can uncomment for more raw output

        response = response.strip("\n")
        pillar_list = [p.strip() for p in response.split(",") if p.strip()]
        
        print(f"DEBUG: Parsed pillar_list for '{current_topic}': {pillar_list}")
        
        time.sleep(1) # Original delay
        return pillar_list
    
    def pillar_queue(self, main_topic, max_base=5, max_topics=10):
        topics_to_process = [(main_topic, main_topic)] # (current_topic, full_lineage_string)

        all_unique_topics_found = set([main_topic])
        final_book_topics = [main_topic] 

        print(f"Starting pillar generation for '{main_topic}' with depth {max_base} and targeting {max_topics} topics...")

        current_depth_level = 0
        while topics_to_process and len(final_book_topics) < max_topics:
            next_level_topics_to_process = []
            
            print(f"Processing depth level {current_depth_level + 1}...")
            
            topics_left = max_topics - len(all_unique_topics_found)
            base = 1
            best = topics_left
            for i in range(max_base):
                current = topics_left - pow(i, len(topics_to_process))
                if (current >= 0 and current < best):
                    base = i

            for topic, lineage in topics_to_process:
                if len(final_book_topics) >= max_topics:
                    break 
                
                print(f"Getting sub-pillars for '{topic}' with lineage: '{lineage}'...")
                try:
                    sub_pillars = self.get_pillars(topic, lineage, base)
                    
                    for sp in sub_pillars:
                        cleaned_sp = sp.strip()
                        if cleaned_sp:  # Check if cleaned_sp is non-empty
                            # Convert to lowercase for case-insensitive comparison
                            cleaned_sp_lower = cleaned_sp.lower()
                            # Convert all_unique_topics_found to lowercase for comparison
                            lowercase_topics = {t.lower() for t in all_unique_topics_found}
                            if cleaned_sp_lower not in lowercase_topics:
                                all_unique_topics_found.add(cleaned_sp)  # Store original case
                                final_book_topics.append(cleaned_sp)  # Store original case
                                new_lineage = f"{cleaned_sp}, {lineage}"
                                next_level_topics_to_process.append((cleaned_sp, new_lineage))
                                
                                if len(final_book_topics) >= max_topics:
                                    break
                except Exception as e:  # This try-except block handles errors from get_pillars
                    print(f"Error processing topic '{topic}': {e}")
            
            current_depth_level += 1
            topics_to_process = next_level_topics_to_process
            print(f"DEBUG: Found {len(topics_to_process)} new topics for next level. Total unique topics collected: {len(final_book_topics)}")

        return final_book_topics

if __name__ == "__main__":
    qb = Quick_Book_Creator()

    if qb.client.is_ready():
        print("--- Testing pillar_queue for book length ---")
        book_topics = qb.pillar_queue("Generative AI in Education", depth=2, max_topics_for_book=5) # Changed topic for robust test
        print(f"Generated topics for book: {len(book_topics)} topics")
        print(book_topics)

        book_topics_2 = qb.pillar_queue("Space Exploration", depth=3, max_topics_for_book=10) # Changed topic for robust test
        print(f"Generated topics for book: {len(book_topics_2)} topics")
        print(book_topics_2)

    else:
        print(f"Cannot run QuickBookCreator functions: {qb.client.get_error_message()}")
