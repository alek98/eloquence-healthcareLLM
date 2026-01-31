import os
from datasets import Dataset

import re
from pathlib import Path

# utils
def filter_json_files(in_path: str):
    'Remove non-json files from a directory.'
    for f in os.listdir(in_path):
        if not f.endswith('.json'):
            os.remove(os.path.join(in_path, f))

def filter_correct_filenames(in_path: str):
    '''
    Filters filenames in the given directory to include only those matching the pattern.
    Removes all other files.
    '''
    for f in Path(in_path).iterdir():
        if not re.match(r'^\d{3}.\.json$', f.name):
            f.unlink()  # Remove files that don't match the pattern

def to_chat_format(row: dict):
    '''
    format from: `{'speaker': 'CALLER', 'text': 'Good afternoon, can you hear me?'}`
    to: `{'role': 'user', 'content': 'Good afternoon, can you hear me?'}`
    '''
    new_transcription = []
    for turn in row['transcription']:
        role = 'user' if turn['speaker'] in ['CALLER', 'POZIVALAC'] else 'assistant'
        new_transcription.append(dict(role=role, content=turn['text']))
    row['transcription'] = new_transcription
    return row

def ensure_user_starts(row: dict):
    '''
    Ensures the user is the first to speak in the conversation.
    If the 'transcription' starts with a non-user message, 
    it prepends an empty user message.
    '''
    empty_msg = dict(role='user', content='')
    if row['transcription'][0]['role'] != 'user':
        row['transcription'].insert(0, empty_msg)
    return row

def create_assistant_turns_dataset(dataset: Dataset):
    '''
    Create a dataset where each example includes the previous turns as input,
    and the assistant's turn as the output. Each row contains:
    - 'input': List of previous turns as input to the assistant
    - 'output': The assistant's turn (current turn)
    - 'call_id': The identifier for the call (conversation)
    - 'turn_id': The index of the assistant turn in the conversation
    '''
    all_assistant_turns = []  # List to store the transformed examples

    for conversation in dataset:
        call_id = conversation.get('call_id')  # Retrieve the unique call ID
        transcription = conversation['transcription']  # Get the transcription (list of turns)

        # Iterate through each turn in the transcription
        for turn_index, turn in enumerate(transcription):
            if turn['role'] != 'assistant': continue

            # Save each assistant turn
            all_assistant_turns.append({
                'input': transcription[:turn_index],
                'output': turn,
                'call_id': call_id,
                'turn_id': turn_index
            })

    return Dataset.from_list(all_assistant_turns)

def validate_role_order(row: dict):
    '''
    Asserts that the roles in the given turns alternate between 'user' and 'assistant',
    starting with 'user'. Raises AssertionError if not.
    '''
    call_id, turns = row['call_id'], row['input']
    error_msg = f'{call_id=} Conversation roles must alternate user/assistant but was {turns}'
    for i, turn in enumerate(turns):
        expected_role = 'user' if i % 2 == 0 else 'assistant'
        assert turn['role'] == expected_role, error_msg
    return row


def validate_transcription_lengths(data_paths: list[str], encoding='utf-8'):
    '''
    Load two JSON datasets and check that each pair of transcriptions has the same length.
    '''
    from datasets import load_dataset

    eng_dataset = load_dataset('json', split='train', data_dir=data_paths[0], encoding=encoding)
    ser_dataset = load_dataset('json', split='train', data_dir=data_paths[1], encoding=encoding)

    for eng_row, ser_row in zip(eng_dataset, ser_dataset):
        call_id = eng_row['call_id']
        assert len(eng_row['transcription']) == len(ser_row['transcription']), f'Transcription length mismatch: {call_id}'