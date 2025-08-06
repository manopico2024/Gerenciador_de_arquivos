import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTreeView, QFileSystemModel,
                             QVBoxLayout, QWidget, QPushButton, QHBoxLayout,
                             QMessageBox, QFileDialog, QLabel)
from PyQt5.QtCore import QDir, Qt
from PyQt5.QtGui import QIcon


class FileManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Gerenciador de Arquivos")
        self.setGeometry(100, 100, 800, 600)
        
        # Widget central e layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout()
        self.central_widget.setLayout(self.layout)
        
        # Barra de status
        self.status_bar = self.statusBar()
        self.current_path_label = QLabel()
        self.status_bar.addPermanentWidget(self.current_path_label)
        
        # Modelo do sistema de arquivos
        self.model = QFileSystemModel()
        self.model.setRootPath("")
        self.model.setFilter(QDir.AllEntries | QDir.NoDotAndDotDot)
        
        # Filtros para tipos de arquivo
        self.file_filters = [
            "Todos os arquivos (*)",
            "Documentos PDF (*.pdf)",
            "Arquivos de texto (*.txt)",
            "Documentos Word (*.doc *.docx)",
            "Arquivos de dados (*.csv *.json *.xml)"
        ]
        
        # Visualização em árvore
        self.tree_view = QTreeView()
        self.tree_view.setModel(self.model)
        self.tree_view.setRootIndex(self.model.index(QDir.homePath()))
        self.tree_view.doubleClicked.connect(self.on_double_click)
        self.tree_view.clicked.connect(self.update_status_bar)
        
        # Botões
        self.btn_layout = QHBoxLayout()
        
        self.btn_add = QPushButton("Adicionar Arquivo")
        self.btn_add.clicked.connect(self.add_file)
        self.btn_layout.addWidget(self.btn_add)
        
        self.btn_remove = QPushButton("Remover Arquivo")
        self.btn_remove.clicked.connect(self.remove_file)
        self.btn_layout.addWidget(self.btn_remove)
        
        self.btn_open = QPushButton("Abrir Arquivo")
        self.btn_open.clicked.connect(self.open_file)
        self.btn_layout.addWidget(self.btn_open)
        
        # Adicionando widgets ao layout principal
        self.layout.addLayout(self.btn_layout)
        self.layout.addWidget(self.tree_view)
        
        # Atualizar barra de status inicial
        self.update_status_bar(self.model.index(QDir.homePath()))
        
    def update_status_bar(self, index):
        file_path = self.model.filePath(index)
        self.current_path_label.setText(f"Caminho: {file_path}")
        
    def on_double_click(self, index):
        file_path = self.model.filePath(index)
        if os.path.isfile(file_path):
            self.open_file_with_default_app(file_path)
            
    def add_file(self):
        # Obter o diretório atual selecionado
        index = self.tree_view.currentIndex()
        if not index.isValid():
            target_dir = QDir.homePath()
        else:
            if self.model.isDir(index):
                target_dir = self.model.filePath(index)
            else:
                target_dir = os.path.dirname(self.model.filePath(index))
        
        # Diálogo para selecionar arquivo para adicionar
        file_dialog = QFileDialog()
        file_dialog.setFileMode(QFileDialog.ExistingFile)
        file_dialog.setNameFilters(self.file_filters)
        file_dialog.setDirectory(target_dir)
        
        if file_dialog.exec_():
            selected_files = file_dialog.selectedFiles()
            for file_path in selected_files:
                try:
                    file_name = os.path.basename(file_path)
                    dest_path = os.path.join(target_dir, file_name)
                    
                    # Verificar se o arquivo já existe
                    if os.path.exists(dest_path):
                        reply = QMessageBox.question(
                            self, 'Arquivo existente',
                            f'O arquivo "{file_name}" já existe. Deseja substituir?',
                            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
                        )
                        if reply == QMessageBox.No:
                            continue
                    
                    # Copiar arquivo
                    with open(file_path, 'rb') as src, open(dest_path, 'wb') as dst:
                        dst.write(src.read())
                        
                    QMessageBox.information(
                        self, 'Sucesso',
                        f'Arquivo "{file_name}" adicionado com sucesso!'
                    )
                    
                except Exception as e:
                    QMessageBox.critical(
                        self, 'Erro',
                        f'Não foi possível adicionar o arquivo:\n{str(e)}'
                    )
    
    def remove_file(self):
        index = self.tree_view.currentIndex()
        if not index.isValid():
            QMessageBox.warning(self, 'Aviso', 'Nenhum arquivo selecionado!')
            return
            
        file_path = self.model.filePath(index)
        
        if os.path.isdir(file_path):
            reply = QMessageBox.question(
                self, 'Confirmar',
                f'Deseja remover a pasta "{os.path.basename(file_path)}" e todo seu conteúdo?',
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                try:
                    # Remover diretório e conteúdo
                    import shutil
                    shutil.rmtree(file_path)
                    QMessageBox.information(
                        self, 'Sucesso',
                        'Pasta removida com sucesso!'
                    )
                except Exception as e:
                    QMessageBox.critical(
                        self, 'Erro',
                        f'Não foi possível remover a pasta:\n{str(e)}'
                    )
        else:
            reply = QMessageBox.question(
                self, 'Confirmar',
                f'Deseja remover o arquivo "{os.path.basename(file_path)}"?',
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                try:
                    os.remove(file_path)
                    QMessageBox.information(
                        self, 'Sucesso',
                        'Arquivo removido com sucesso!'
                    )
                except Exception as e:
                    QMessageBox.critical(
                        self, 'Erro',
                        f'Não foi possível remover o arquivo:\n{str(e)}'
                    )
    
    def open_file(self):
        index = self.tree_view.currentIndex()
        if not index.isValid():
            QMessageBox.warning(self, 'Aviso', 'Nenhum arquivo selecionado!')
            return
            
        file_path = self.model.filePath(index)
        if os.path.isfile(file_path):
            self.open_file_with_default_app(file_path)
        else:
            QMessageBox.information(
                self, 'Informação',
                'Por favor, selecione um arquivo para abrir.'
            )
    
    def open_file_with_default_app(self, file_path):
        try:
            import platform
            if platform.system() == 'Windows':
                os.startfile(file_path)
            elif platform.system() == 'Darwin':  # macOS
                os.system(f'open "{file_path}"')
            else:  # Linux e outros
                os.system(f'xdg-open "{file_path}"')
        except Exception as e:
            QMessageBox.critical(
                self, 'Erro',
                f'Não foi possível abrir o arquivo:\n{str(e)}'
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Estilo moderno
    
    # Definir ícone (opcional)
    try:
        app.setWindowIcon(QIcon.fromTheme('system-file-manager'))
    except:
        pass
    
    window = FileManager()
    window.show()
    sys.exit(app.exec_())