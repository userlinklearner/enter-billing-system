#!/usr/bin/env python3
"""
PDF Generation Test for Enter Billing System
Test if PDF generation works on this system
"""

import os
import sys
from pathlib import Path

def test_pdf_generation():
    """Test PDF generation with various strategies"""
    print("🔧 TESTE DE GERAÇÃO DE PDF")
    print("=" * 50)
    
    # Test 1: Check ReportLab installation
    print("\n1️⃣ Testando instalação do ReportLab...")
    try:
        import reportlab
        print(f"✅ ReportLab versão: {reportlab.Version}")
    except ImportError as e:
        print(f"❌ ReportLab não instalado: {e}")
        print("📦 Instale com: pip install reportlab")
        return False
    
    # Test 2: Test basic import with patches
    print("\n2️⃣ Testando importação com patches...")
    try:
        # Apply patches before importing
        os.environ.update({
            'REPORTLAB_MD5_CACHE': '0',
            'REPORTLAB_DISABLE_MD5': '1',
            'PYTHONHASHSEED': '0'
        })
        
        import hashlib
        original_md5 = hashlib.md5
        
        def patched_md5(*args, **kwargs):
            kwargs.pop('usedforsecurity', None)
            return original_md5(*args, **kwargs)
        
        hashlib.md5 = patched_md5
        
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet
        
        print("✅ Importação com patches: OK")
        
    except Exception as e:
        print(f"❌ Erro na importação: {e}")
        return False
    
    # Test 3: Generate simple test PDF
    print("\n3️⃣ Testando geração de PDF simples...")
    try:
        test_pdf = Path("test_simple.pdf")
        
        doc = SimpleDocTemplate(str(test_pdf), pagesize=letter)
        styles = getSampleStyleSheet()
        elements = [
            Paragraph("TESTE DE PDF", styles['Title']),
            Paragraph("Este é um teste simples de geração de PDF.", styles['Normal'])
        ]
        
        doc.build(elements)
        
        if test_pdf.exists():
            print("✅ PDF simples gerado com sucesso!")
            test_pdf.unlink()  # Clean up
        else:
            print("❌ Arquivo PDF não foi criado")
            return False
            
    except Exception as e:
        print(f"❌ Erro na geração de PDF simples: {e}")
        return False
    
    # Test 4: Generate complex test PDF with table
    print("\n4️⃣ Testando geração de PDF com tabela...")
    try:
        from reportlab.platypus import Table, TableStyle, Spacer
        from reportlab.lib import colors
        from reportlab.lib.units import inch
        
        test_pdf = Path("test_complex.pdf")
        
        doc = SimpleDocTemplate(str(test_pdf), pagesize=letter)
        styles = getSampleStyleSheet()
        elements = []
        
        # Header
        elements.append(Paragraph("PRÉ-FATURAMENTO - TESTE", styles['Title']))
        elements.append(Spacer(1, 20))
        
        # Table
        data = [
            ['Descrição', 'Valor'],
            ['Casos', '1.000'],
            ['Valor Bruto', 'R$ 150.000,00'],
            ['Valor Líquido', 'R$ 140.250,00']
        ]
        
        table = Table(data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        doc.build(elements)
        
        if test_pdf.exists():
            print("✅ PDF complexo gerado com sucesso!")
            print(f"📁 Arquivo salvo como: {test_pdf.absolute()}")
            
            # Keep this file for inspection
            print("🔍 Verifique o arquivo para confirmar que está correto")
            return True
        else:
            print("❌ Arquivo PDF complexo não foi criado")
            return False
            
    except Exception as e:
        print(f"❌ Erro na geração de PDF complexo: {e}")
        print(f"   Detalhes: {type(e).__name__}: {str(e)}")
        return False

def suggest_fixes():
    """Suggest fixes for PDF generation issues"""
    print("\n🔧 SOLUÇÕES PARA PROBLEMAS DE PDF:")
    print("=" * 40)
    print()
    print("1️⃣ ATUALIZAR REPORTLAB:")
    print("   pip uninstall reportlab")
    print("   pip install reportlab==3.6.0")
    print()
    print("2️⃣ INSTALAR VERSÃO ESPECÍFICA:")
    print("   pip install 'reportlab<4.0'")
    print()
    print("3️⃣ USAR CONDA (se disponível):")
    print("   conda install -c conda-forge reportlab")
    print()
    print("4️⃣ VERIFICAR PYTHON:")
    print(f"   Versão atual: {sys.version}")
    print("   Recomendado: Python 3.8-3.11")

if __name__ == '__main__':
    success = test_pdf_generation()
    
    if success:
        print("\n🎉 TESTE CONCLUÍDO COM SUCESSO!")
        print("✅ PDFs serão gerados corretamente no sistema principal")
    else:
        print("\n❌ TESTE FALHOU")
        suggest_fixes()
        print("\n💡 Alternativa: O sistema usará arquivos HTML profissionais")
