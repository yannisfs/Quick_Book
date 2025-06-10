import networkx as nx
import matplotlib.pyplot as plt
from quick_book_creator import Quick_Book_Creator # Import Quick_Book_Creator
import os

class TermTreeVisualizer:
    def __init__(self):
        self.qb = Quick_Book_Creator()
        if not self.qb.client.is_ready():
            print("Warning: Quick_Book_Creator's API client is not ready. Tree visualization might not work correctly.")
            self.graph_data = {}
        else:
            self.graph_data = {}

    def generate_and_visualize_tree(self, main_topic: str, depth: int = 2, output_image_filename: str = "term_tree.png"):
        if not self.qb.client.is_ready():
            print(f"Error: Cannot generate tree. Gemini API client is not ready: {self.qb.client.get_error_message()}")
            return

        print(f"Generating term tree for '{main_topic}' up to depth {depth}...")
        self.graph_data = self.qb.pillar_queue(main_topic, depth)

        if not self.graph_data:
            print("No terms generated to build a tree. Please check API calls or topic.")
            return

        G = nx.DiGraph()

        for parent, children in self.graph_data.items():
            G.add_node(parent)
            for child in children:
                G.add_node(child)
                G.add_edge(parent, child)

        print(f"Building visualization with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges...")

        plt.figure(figsize=(12, 8))
        
        pos = nx.spring_layout(G, k=0.8, iterations=50)

        nx.draw_networkx_nodes(G, pos, node_size=3000, node_color="skyblue", alpha=0.9, linewidths=1, edgecolors="gray")
        nx.draw_networkx_edges(G, pos, edge_color="gray", arrows=True, arrowsize=20)
        nx.draw_networkx_labels(G, pos, font_size=9, font_weight="bold")

        plt.title(f"Term Tree for '{main_topic}' (Depth {depth})", size=15)
        plt.axis("off")
        plt.tight_layout()
        plt.savefig(output_image_filename, format="png", dpi=300)
        print(f"Tree visualization saved to {output_image_filename}")
        plt.show()

if __name__ == "__main__":
    # This block is for testing TermTreeVisualizer in isolation
    # You would typically run main.py to use all components together
    visualizer = TermTreeVisualizer()
    visualizer.generate_and_visualize_tree("Artificial Intelligence", depth=1, output_image_filename="ai_term_tree.png")
