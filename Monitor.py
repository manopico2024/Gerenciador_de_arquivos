import sys
import time
import psutil
import random
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QWidget, 
                            QLabel, QHBoxLayout, QPushButton)
from PyQt5.QtCore import QTimer
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt


class PerformanceMonitor(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Monitor de Performance - FPS e Memória")
        self.setGeometry(100, 100, 800, 600)
        
        # Variáveis para armazenar dados
        self.fps_data = []
        self.memory_data = []
        self.time_data = []
        self.max_data_points = 100
        self.last_time = time.time()
        self.frame_count = 0
        self.fps = 0
        
        # Configuração da interface
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout()
        self.central_widget.setLayout(self.layout)
        
        # Painel de informações
        self.info_panel = QHBoxLayout()
        
        self.fps_label = QLabel("FPS: 0")
        self.info_panel.addWidget(self.fps_label)
        
        self.memory_label = QLabel("Memória: 0%")
        self.info_panel.addWidget(self.memory_label)
        
        self.cpu_label = QLabel("CPU: 0%")
        self.info_panel.addWidget(self.cpu_label)
        
        self.layout.addLayout(self.info_panel)
        
        # Botões de controle
        self.control_panel = QHBoxLayout()
        
        self.start_button = QPushButton("Iniciar")
        self.start_button.clicked.connect(self.start_monitoring)
        self.control_panel.addWidget(self.start_button)
        
        self.stop_button = QPushButton("Parar")
        self.stop_button.clicked.connect(self.stop_monitoring)
        self.control_panel.addWidget(self.stop_button)
        
        self.reset_button = QPushButton("Resetar")
        self.reset_button.clicked.connect(self.reset_data)
        self.control_panel.addWidget(self.reset_button)
        
        self.layout.addLayout(self.control_panel)
        
        # Configuração dos gráficos
        self.figure = Figure(figsize=(10, 8), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        self.layout.addWidget(self.canvas)
        
        # Criar subplots
        self.ax1 = self.figure.add_subplot(211)
        self.ax2 = self.figure.add_subplot(212)
        
        self.setup_plots()
        
        # Timer para atualização
        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self.update_monitor)
        self.update_interval = 100  # ms
        
        # Timer para simular carga (gerar FPS)
        self.load_timer = QTimer()
        self.load_timer.timeout.connect(self.generate_load)
        self.load_timer.start(16)  # ~60 FPS
        
    def setup_plots(self):
        """Configura os gráficos iniciais"""
        self.ax1.clear()
        self.ax1.set_title('Monitor de FPS')
        self.ax1.set_ylabel('FPS')
        self.ax1.set_ylim(0, 100)
        self.ax1.grid(True)
        self.fps_line, = self.ax1.plot([], [], 'r-', label='FPS')
        self.ax1.legend()
        
        self.ax2.clear()
        self.ax2.set_title('Uso de Memória')
        self.ax2.set_ylabel('Uso (%)')
        self.ax2.set_ylim(0, 100)
        self.ax2.grid(True)
        self.memory_line, = self.ax2.plot([], [], 'b-', label='Memória')
        self.ax2.legend()
        
        self.figure.tight_layout()
        self.canvas.draw()
    
    def start_monitoring(self):
        """Inicia o monitoramento"""
        self.monitor_timer.start(self.update_interval)
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
    
    def stop_monitoring(self):
        """Para o monitoramento"""
        self.monitor_timer.stop()
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
    
    def reset_data(self):
        """Reseta todos os dados"""
        self.fps_data = []
        self.memory_data = []
        self.time_data = []
        self.update_plots()
    
    def generate_load(self):
        """Gera carga para calcular FPS"""
        self.frame_count += 1
        current_time = time.time()
        delta = current_time - self.last_time
        
        if delta >= 1.0:  # Atualiza FPS a cada segundo
            self.fps = self.frame_count / delta
            self.frame_count = 0
            self.last_time = current_time
    
    def update_monitor(self):
        """Atualiza os dados de monitoramento"""
        # Obter uso de memória
        memory_percent = psutil.virtual_memory().percent
        
        # Obter uso de CPU
        cpu_percent = psutil.cpu_percent()
        
        # Atualizar dados
        current_time = time.time()
        self.time_data.append(current_time)
        self.fps_data.append(self.fps)
        self.memory_data.append(memory_percent)
        
        # Manter apenas os últimos N pontos de dados
        if len(self.time_data) > self.max_data_points:
            self.time_data = self.time_data[-self.max_data_points:]
            self.fps_data = self.fps_data[-self.max_data_points:]
            self.memory_data = self.memory_data[-self.max_data_points:]
        
        # Atualizar labels
        self.fps_label.setText(f"FPS: {self.fps:.1f}")
        self.memory_label.setText(f"Memória: {memory_percent:.1f}%")
        self.cpu_label.setText(f"CPU: {cpu_percent:.1f}%")
        
        # Atualizar gráficos
        self.update_plots()
    
    def update_plots(self):
        """Atualiza os gráficos com os novos dados"""
        if not self.time_data:
            return
            
        # Converter tempo para segundos relativos
        time_relative = [t - self.time_data[0] for t in self.time_data]
        
        # Atualizar gráfico de FPS
        self.fps_line.set_data(time_relative, self.fps_data)
        self.ax1.set_xlim(0, max(time_relative))
        self.ax1.relim()
        self.ax1.autoscale_view(scalex=False, scaley=True)
        
        # Atualizar gráfico de memória
        self.memory_line.set_data(time_relative, self.memory_data)
        self.ax2.set_xlim(0, max(time_relative))
        self.ax2.relim()
        self.ax2.autoscale_view(scalex=False, scaley=True)
        
        # Redesenhar o canvas
        self.canvas.draw()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Configurar estilo para gráficos
    plt.style.use('ggplot')
    
    monitor = PerformanceMonitor()
    monitor.show()
    sys.exit(app.exec_())