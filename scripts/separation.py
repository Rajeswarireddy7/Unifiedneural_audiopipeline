import shutil

def separate_target_speaker(mixture_path, target_path, output_path):
    shutil.copy(mixture_path, output_path)
    return output_path
