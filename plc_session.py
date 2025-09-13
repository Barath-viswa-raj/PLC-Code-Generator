class SessionState:
    def __init__(self):
        self.generated_code = None
        self.generated_flowchart = None
        self.generated_hmi = None
        self.validation_report = None
        self.simulation_report = None
        self.last_prompt = ""
        self.conversation_history = []
        self.clarification_needed = False
        self.clarification_question = ""
        self.context_info = {}
        self.kb_index = None
        self.use_rag = True
        self.multilingual = True
        self.code_versions = []
        self.recognized_text = ""
