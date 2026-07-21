"""
setup.py — One-click dependency installer + NLTK corpus downloader.
Run: python setup.py
"""
import subprocess
import sys
import os

def run(cmd):
    print(f"\n>>> {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False)
    return result.returncode == 0

def main():
    print("=" * 60)
    print("  SentiAI — Setup Script")
    print("  Installing dependencies and NLP models...")
    print("=" * 60)

    # Upgrade pip
    run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'])

    # Install requirements
    req_file = os.path.join(os.path.dirname(__file__), 'requirements.txt')
    if not run([sys.executable, '-m', 'pip', 'install', '-r', req_file]):
        print("\n❌ Failed to install requirements. Please check your Python environment.")
        sys.exit(1)

    # Download NLTK data
    print("\n>>> Downloading NLTK corpora...")
    import nltk
    for corpus in ['punkt', 'averaged_perceptron_tagger', 'brown',
                   'wordnet', 'stopwords', 'vader_lexicon', 'punkt_tab']:
        try:
            nltk.download(corpus, quiet=True)
            print(f"    ✓ {corpus}")
        except Exception as e:
            print(f"    ⚠ {corpus}: {e}")

    # Download TextBlob corpora
    print("\n>>> Downloading TextBlob corpora...")
    run([sys.executable, '-m', 'textblob.download_corpora'])

    # Verify NRCLex
    print("\n>>> Verifying NRCLex...")
    try:
        from nrclex import NRCLex
        test = NRCLex("I am happy and excited")
        print(f"    ✓ NRCLex working. Emotions: {list(test.affect_frequencies.keys())[:4]}...")
    except Exception as e:
        print(f"    ⚠ NRCLex issue: {e}")

    # Create required directories
    for d in ['uploads', 'exports', 'static/css', 'static/js', 'sample_data']:
        os.makedirs(d, exist_ok=True)

    print("\n" + "=" * 60)
    print("  ✅ Setup complete!")
    print("  Run the app with: python app.py")
    print("  Then open: http://127.0.0.1:5000")
    print("=" * 60)

if __name__ == '__main__':
    main()
