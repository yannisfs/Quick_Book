import networkx as nx
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend, safe for all threads
import matplotlib.pyplot as plt
from quick_book_creator import Quick_Book_Creator  # Import Quick_Book_Creator
import os

class TermTreeVisualizer:
    def __init__(self):
        self.qb = Quick_Book_Creator()
        if not self.qb.client.is_ready():
            print("Warning: Quick_Book_Creator's API client is not ready. Tree visualization might not work correctly.")
            self.graph_data = {}
        else:
            self.graph_data = {}

    def generate_and_visualize_tree(self, main_topic: str, max_base: int = 5, max_topics: int = 10, output_image_filename: str = "term_tree.png"):
        if not self.qb.client.is_ready():
            print(f"Error: Cannot generate tree. Gemini API client is not ready: {self.qb.client.get_error_message()}")
            return

        print(f"Generating term tree for '{main_topic}' up to {max_topics} topics ...")
        self.graph_data = self.qb.pillar_queue(main_topic, max_base, max_topics)

        if not self.graph_data:
            print("No terms generated to build a tree. Please check API calls or topic.")
            return

        # Debug: Check the structure of graph_data
        print(type(self.graph_data), self.graph_data)

        G = nx.DiGraph()
        
        try:
            # Check if the list has at least one element
            if not self.graph_data or len(self.graph_data) < 1:
                print("Error: graph_data is empty or too short to form a tree")
                return

            # Assume first element is the parent, rest are children
            parent = self.graph_data[0]  # e.g., 'Artificial Intelligence'
            G.add_node(parent)

            # Add each subsequent element as a child
            for child in self.graph_data[1:]:
                G.add_node(child)
                G.add_edge(parent, child)  # Edge from parent to child
        except IndexError as e:
            print(f"Error: Issue accessing elements in graph_data - {e}")
            return
        except Exception as e:
            print(f"Unexpected error in graph construction: {e}")
            return

        print(f"Building visualization with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges...")

        try:
            plt.figure(figsize=(12, 8))
            pos = nx.spring_layout(G, k=0.8, iterations=50)

            nx.draw_networkx_nodes(G, pos, node_size=3000, node_color="skyblue", alpha=0.9, linewidths=1, edgecolors="gray")
            nx.draw_networkx_edges(G, pos, edge_color="gray", arrows=True, arrowsize=20)
            nx.draw_networkx_labels(G, pos, font_size=9, font_weight="bold")

            plt.title(f"Term Tree for '{main_topic}' (Depth {max_topics})", size=15)
            plt.axis("off")
            plt.tight_layout()
            plt.savefig(output_image_filename, format="png", dpi=300)
            print(f"Tree visualization saved to {output_image_filename}")
            # Comment out plt.show() to avoid GUI issues; uncomment if running on main thread and interactive display is needed
            # plt.show()
        except Exception as e:
            print(f"Error during visualization: {e}")
        finally:
            plt.close()  # Clean up to avoid memory issues

if __name__ == "__main__":
    # This block is for testing TermTreeVisualizer in isolation
    # You would typically run main.py to use all components together
    visualizer = TermTreeVisualizer()
    visualizer.generate_and_visualize_tree("Artificial Intelligence", max_base=2, max_topics=10, output_image_filename="ai_term_tree.png")