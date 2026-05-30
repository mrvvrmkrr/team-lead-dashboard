import os
import py_compile
import sys

def check_syntax(file_path):
    try:
        py_compile.compile(file_path, doraise=True)
        return True, None
    except py_compile.PyCompileError as e:
        return False, str(e)

def main():
    print("Dashboard Python Kodları Sözdizimi (Syntax) Doğrulama Süreci Başlatıldı...")
    print("-" * 60)
    
    project_dir = os.path.dirname(os.path.abspath(__file__))
    has_errors = False
    checked_files = 0
    
    for root, dirs, files in os.walk(project_dir):
        # Exclude hidden folders like .git, checking relative path
        rel_root = os.path.relpath(root, project_dir)
        if any(part.startswith('.') and not part == '.' for part in rel_root.split(os.sep)):
            continue
            
        for file in files:
            if file.endswith('.py') and file != 'verify.py':
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, project_dir)
                
                # Mock _anvil_designer files if they don't exist for compilation
                # since we only wrote the __init__.py files, they import from _anvil_designer
                # which doesn't exist locally. We can temporarily create a stub or just parse check.
                # To compile files importing from ._anvil_designer, we can inject a mock _anvil_designer.py.
                
                checked_files += 1
                success, error_msg = check_syntax(file_path)
                
                if success:
                    print(f"[BAŞARILI] {rel_path}")
                else:
                    # If it's an import error about _anvil_designer, it is expected,
                    # but if it's a syntax error, it's a real bug.
                    # Since py_compile.compile checks syntax (not import existence at runtime),
                    # importing non-existent modules in python works for compiling but can throw errors in compile if they are inside exec/eval.
                    # Actually, py_compile doesn't execute imports, it just parses the AST.
                    # So syntax errors (like indentation, parentheses, colons) will be caught,
                    # which is exactly what we want!
                    print(f"[HATA] {rel_path}")
                    print(f"       Detay: {error_msg}")
                    has_errors = True
                    
    print("-" * 60)
    if has_errors:
        print("Sözdizimi doğrulama sırasında bazı dosyalar hata verdi. Lütfen yukarıdaki hataları kontrol edin.")
        sys.exit(1)
    else:
        print(f"Toplam {checked_files} Python dosyası kontrol edildi. Hepsi SÖZDİZİMİ AÇISINDAN DOĞRU!")
        sys.exit(0)

if __name__ == "__main__":
    main()
