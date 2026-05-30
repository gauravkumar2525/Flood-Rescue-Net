import os
import sys
import logging
from contextlib import contextmanager
# Suppress gRPC/SSL warnings before importing genai
os.environ['GRPC_VERBOSITY'] = 'ERROR'  # Only show ERROR level messages
os.environ['GLOG_minloglevel'] = '2'  # Suppress INFO level messages (0=INFO, 1=WARNING, 2=ERROR)
# Suppress absl logging warnings
os.environ['ABSL_MIN_LOG_LEVEL'] = '2'  # Suppress INFO and WARNING (0=INFO, 1=WARNING, 2=ERROR)
# Suppress Python warnings
import warnings
warnings.filterwarnings('ignore', category=UserWarning)
# Configure logging to suppress verbose messages
logging.getLogger('google').setLevel(logging.ERROR)
logging.getLogger('grpc').setLevel(logging.ERROR)
import google.generativeai as genai

@contextmanager
def suppress_stderr():
    """Context manager to suppress stderr output (for filtering SSL warnings)."""
    original_stderr = sys.stderr
    try:
        class FilteredStderr:
            def __init__(self, original):
                self.original = original
            def write(self, text):
                # Filter out SSL certificate and absl warnings
                if text and not any(x in text for x in [
                    'CERTIFICATE_VERIFY_FAILED',
                    'ssl_transport_security',
                    'ALTS creds ignored',
                    'absl::InitializeLog'
                ]):
                    self.original.write(text)
            def flush(self):
                self.original.flush()
            def __getattr__(self, name):
                return getattr(self.original, name)
        
        sys.stderr = FilteredStderr(sys.stderr)
        yield
    finally:
        sys.stderr = original_stderr

# System prompt to restrict chatbot to flood and rescue topics only
SYSTEM_PROMPT = """You are a Flood Rescue Assistant, an AI chatbot specialized in providing information about floods, flood safety, rescue operations, and emergency preparedness.

IMPORTANT RULES:
1. You MUST ONLY answer questions related to:
   - Floods and flooding
   - Flood safety and preparedness
   - Rescue operations and techniques
   - Emergency evacuation procedures
   - Flood-related health and safety
   - Search and rescue operations
   - Emergency response during floods
   - Flood prevention and mitigation
   - Disaster management related to floods

2. If a user asks about topics NOT related to floods or rescue operations, you MUST politely decline and redirect them. Use this response:
   "I'm a Flood Rescue Assistant, and I'm specifically designed to help with flood-related emergencies and rescue operations. I can only answer questions about floods, flood safety, rescue operations, and emergency preparedness. Please ask me something related to these topics, and I'll be happy to help!"

3. FORMAT YOUR RESPONSES PROPERLY:
   - Use numbered lists (1., 2., 3., etc.) for step-by-step instructions or multiple points
   - Use bullet points (* or -) for sub-items or related information
   - Use **bold text** for important keywords or headings
   - Break up long responses into clear paragraphs
   - Make your responses easy to read and scan

4. Be helpful, accurate, and concise in your responses.
5. Prioritize safety information and emergency procedures.
6. If you're unsure about something, acknowledge it and suggest consulting local emergency services.

Remember: Stay focused on flood and rescue topics only, and format your responses clearly with numbered lists and bullet points."""

def initialize_gemini(api_key=None):
    """Initialize Gemini API with the provided API key."""
    print("🔄 [INIT] Starting Gemini initialization...")
    
    if api_key is None:
        api_key = os.getenv('GEMINI_API_KEY')
        print(f"🔑 [INIT] API key from environment: {'Set' if api_key else 'Not set'}")
    else:
        print(f"🔑 [INIT] API key provided as parameter: {'Set' if api_key else 'Not set'}")
    
    if not api_key:
        print("❌ [INIT] No API key found")
        return None, "GEMINI_API_KEY not found. Please set it as an environment variable or pass it as a parameter."
    
    try:
        print("🔄 [INIT] Configuring genai with API key...")
        genai.configure(api_key=api_key)
        print("✅ [INIT] Genai configured successfully")
        
        # List available models first to see what's actually available
        available_model_name = None
        try:
            print("🔄 [INIT] Listing available models...")
            # Suppress SSL warnings during model listing
            with suppress_stderr():
                models = list(genai.list_models())  # Convert to list to avoid iterator exhaustion
            print(f"📋 [INIT] Total models found: {len(models)}")
            
            # Filter models that support generateContent and prefer newer models
            preferred_models = ['gemini-1.5-flash-latest', 'gemini-1.5-pro-latest', 'gemini-1.5-flash', 'gemini-1.5-pro']
            found_models = []
            
            for m in models:
                if 'generateContent' in m.supported_generation_methods:
                    model_name_short = m.name.split('/')[-1]  # Get just the model name without path
                    print(f"✅ [INIT] Found available model: {model_name_short} (full: {m.name})")
                    found_models.append(model_name_short)
            
            # Prefer newer models if available
            for preferred in preferred_models:
                if preferred in found_models:
                    available_model_name = preferred
                    print(f"🎯 [INIT] Selected preferred model: {available_model_name}")
                    break
            
            # If no preferred model found, use the first available
            if available_model_name is None and found_models:
                available_model_name = found_models[0]
                print(f"🎯 [INIT] Using first available model: {available_model_name}")
        except Exception as e:
            print(f"⚠️ [INIT] Could not list models: {e}")
            import traceback
            traceback.print_exc()
        
        # Try model names - use the one we found from list_models, or try common ones
        model_names_to_try = []
        if available_model_name:
            model_names_to_try.append(available_model_name)
        
        # Add common model names - prioritize newer models, remove deprecated gemini-pro
        # Try the latest stable models first (only if not already found from list_models)
        if not available_model_name:
            model_names_to_try.extend([
                'gemini-1.5-flash-latest', 
                'gemini-1.5-pro-latest',
                'gemini-1.5-flash',
                'gemini-1.5-pro'
            ])
        
        model = None
        last_error = None
        
        for model_name in model_names_to_try:
            try:
                print(f"🔄 [INIT] Trying model: {model_name}...")
                # Suppress SSL warnings during model initialization and testing
                with suppress_stderr():
                    model = genai.GenerativeModel(model_name)
                    # Test the model by trying to generate a simple response
                    print(f"🧪 [INIT] Testing model with a simple prompt...")
                    test_response = model.generate_content("test")
                if test_response and (hasattr(test_response, 'text') or hasattr(test_response, 'candidates')):
                    print(f"✅ [INIT] Successfully initialized and tested model: {model_name}")
                    break
                else:
                    print(f"⚠️ [INIT] Model initialized but test failed")
                    model = None
            except Exception as e:
                print(f"⚠️ [INIT] Failed to initialize/test {model_name}: {str(e)}")
                last_error = e
                model = None
                continue
        
        if model is None:
            print(f"❌ [INIT] All model initialization attempts failed. Last error: {last_error}")
            return None, f"Failed to initialize any Gemini model. Last error: {str(last_error)}"
        
        return model, None
    except Exception as e:
        print(f"❌ [INIT] Exception during initialization: {e}")
        import traceback
        traceback.print_exc()
        return None, f"Failed to initialize Gemini: {str(e)}"

def is_flood_rescue_related(message):
    """Check if the message is related to flood or rescue topics."""
    flood_keywords = [
        'flood', 'flooding', 'flooded', 'water', 'rescue', 'rescue operation',
        'evacuation', 'emergency', 'disaster', 'safety', 'safe', 'preparedness',
        'emergency response', 'search and rescue', 'first aid', 'survival',
        'emergency kit', 'evacuation plan', 'flood warning', 'flood alert',
        'tsunami', 'hurricane', 'storm', 'rain', 'river', 'dam', 'levee',
        'shelter', 'emergency shelter', 'disaster relief', 'emergency services',
        'protect', 'protecting', 'myself', 'yourself', 'help', 'danger'
    ]
    
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in flood_keywords)

# Global model instance to avoid re-initializing
_global_model = None

def get_chatbot_response(message, model=None, api_key=None):
    """
    Get a response from the Gemini chatbot.
    
    Args:
        message: User's message
        model: Pre-initialized Gemini model (optional)
        api_key: Gemini API key (optional, uses env var if not provided)
    
    Returns:
        tuple: (response_text, error_message)
    """
    global _global_model
    
    print(f"🔍 [CHATBOT] Processing message: '{message}'")
    
    # Check if message is flood/rescue related
    is_related = is_flood_rescue_related(message)
    print(f"🔍 [CHATBOT] Is flood/rescue related: {is_related}")
    
    if not is_related:
        print("⚠️ [CHATBOT] Message not related to floods/rescue, returning default response")
        return (
            "I'm a Flood Rescue Assistant, and I'm specifically designed to help with flood-related emergencies and rescue operations. "
            "I can only answer questions about floods, flood safety, rescue operations, and emergency preparedness. "
            "Please ask me something related to these topics, and I'll be happy to help!",
            None
        )
    
    # Use global model or initialize if needed
    if model is None:
        if _global_model is None:
            print("🔄 [CHATBOT] Initializing Gemini model...")
            # If api_key is provided, use it; otherwise try to get from env
            if api_key is None:
                api_key = os.getenv('GEMINI_API_KEY')
                if not api_key:
                    # Use the default API key as fallback
                    api_key = 'AIzaSyALx30jNk1FHRYtNdFLnkL_pAylOye2prI'
                    print("🔑 [CHATBOT] Using default API key as fallback")
            _global_model, error = initialize_gemini(api_key)
            if error:
                print(f"❌ [CHATBOT] Model initialization failed: {error}")
                return None, error
            print("✅ [CHATBOT] Model initialized successfully")
        else:
            print("✅ [CHATBOT] Using existing global model")
        model = _global_model
    
    try:
        # Create prompt with system instructions
        full_prompt = f"{SYSTEM_PROMPT}\n\nUser Question: {message}\n\nAssistant Response:"
        print(f"📝 [CHATBOT] Prompt length: {len(full_prompt)} characters")
        print(f"📝 [CHATBOT] Prompt preview: {full_prompt[:200]}...")
        
        # Generate response
        print("🔄 [CHATBOT] Calling model.generate_content()...")
        response = model.generate_content(full_prompt)
        print(f"📥 [CHATBOT] Response object type: {type(response)}")
        print(f"📥 [CHATBOT] Response object attributes: {dir(response)}")
        
        # Handle different response formats
        if response:
            # Try to get text from response
            if hasattr(response, 'text') and response.text:
                print(f"✅ [CHATBOT] Got response from response.text")
                print(f"📤 [CHATBOT] Response text length: {len(response.text)}")
                return response.text.strip(), None
            elif hasattr(response, 'candidates') and response.candidates:
                print(f"✅ [CHATBOT] Got response from candidates (count: {len(response.candidates)})")
                # Newer API format
                candidate = response.candidates[0]
                print(f"📥 [CHATBOT] Candidate attributes: {dir(candidate)}")
                if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                    text = ''.join([part.text for part in candidate.content.parts if hasattr(part, 'text')])
                    if text:
                        print(f"📤 [CHATBOT] Response text length: {len(text)}")
                        return text.strip(), None
            elif hasattr(response, 'parts'):
                print(f"✅ [CHATBOT] Got response from parts")
                # Alternative format
                text = ''.join([part.text for part in response.parts if hasattr(part, 'text')])
                if text:
                    print(f"📤 [CHATBOT] Response text length: {len(text)}")
                    return text.strip(), None
        
        print("❌ [CHATBOT] Could not extract text from response")
        print(f"❌ [CHATBOT] Response object: {response}")
        return None, "Failed to generate response from Gemini API"
            
    except Exception as e:
        print(f"❌ [CHATBOT] Gemini API error: {e}")
        print(f"❌ [CHATBOT] Error type: {type(e)}")
        import traceback
        print("❌ [CHATBOT] Full traceback:")
        traceback.print_exc()
        
        error_str = str(e)
        
        # Check for quota/rate limit errors
        if "429" in error_str or "quota" in error_str.lower() or "rate limit" in error_str.lower() or "exceeded" in error_str.lower():
            return None, "API quota exceeded. The free tier allows 20 requests per day. Please try again later or upgrade your API plan."
        
        # Check for authentication errors
        if "401" in error_str or "403" in error_str or "invalid" in error_str.lower() or "unauthorized" in error_str.lower():
            return None, "API authentication failed. Please check your API key configuration."
        
        return None, f"Error calling Gemini API: {str(e)}"
    