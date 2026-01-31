import os
import platform
from dotenv import load_dotenv
from pathlib import Path

# ------------------- Initialization ----------------------
# ---------------------------------------------------------

def init():
    '''
    Initialize environment variables and cache directories for remote server,
    HuggingFace, and Torch.
    '''
    # Suppress all warnings
    import warnings
    warnings.filterwarnings("ignore")

    # Load environment variables from .env if present
    dotenv_path = Path('env')
    if dotenv_path.exists():
        load_dotenv(dotenv_path)

    # Mark as remote server if running on Linux
    if platform.system() == 'Linux':
        os.environ['REMOTE_SERVER'] = 'yes'

    # Warn if HuggingFace token is missing
    if not os.getenv('HF_TOKEN'):
        print('Warning: missing HF_TOKEN env variable')

    # Setup huggingface manually if encountering problems:
    # from huggingface_hub import login
    # login(token=os.getenv('HF_TOKEN'))
    hf_home = os.getenv('HF_HOME', '/tmp/huggingface_cache')
    os.environ['HF_HOME'] = hf_home
    from huggingface_hub.constants import hf_cache_home
    assert hf_cache_home == os.environ['HF_HOME']

    # Set Torch cache directories if on remote server
    if os.environ.get('REMOTE_SERVER'):
        os.environ['TORCHINDUCTOR_CACHE_DIR'] = '/tmp/mytorch_cache'
        os.environ['TORCH_HOME'] = '/tmp/mytorch_home'
