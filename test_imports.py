import sys
print("Starting imports...")
sys.stdout.flush()

try:
    print("Importing hippocampus...")
    sys.stdout.flush()
    from brain.hippocampus import Hippocampus

    print("Importing brainstem...")
    sys.stdout.flush()
    from brain.brainstem import Brainstem

    print("Importing amygdala...")
    sys.stdout.flush()
    from brain.amygdala import Amygdala

    print("Importing pfc...")
    sys.stdout.flush()
    from brain.pfc import PrefrontalCortex

    print("Importing thalamus...")
    sys.stdout.flush()
    from brain.thalamus import Thalamus

    print("Importing cerebral_cortex...")
    sys.stdout.flush()
    from brain.cerebral_cortex import CerebralCortex

    print("All imports successful.")
    sys.stdout.flush()
except Exception as e:
    print(f"Error: {e}")
