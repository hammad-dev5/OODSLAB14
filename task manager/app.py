from flask import Flask, render_template_string, request, jsonify
import csv
import os
from datetime import datetime
from threading import Lock

app = Flask(__name__)

# File path for CSV storage
CSV_FILE = 'tasks.csv'
file_lock = Lock()

# Initialize CSV file with headers if it doesn't exist
def init_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['ID', 'Task', 'Priority', 'Status', 'Created'])

init_csv()

# Read tasks from CSV
def read_tasks():
    with file_lock:
        tasks = []
        try:
            with open(CSV_FILE, 'r', newline='', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                tasks = list(reader)
        except Exception as e:
            print(f"Error reading CSV: {e}")
        return tasks

# Write tasks to CSV (sorted by priority and status)
def write_tasks(tasks):
    with file_lock:
        # Sort tasks: High priority first, then by status (Pending before Completed)
        priority_order = {'High': 0, 'Medium': 1, 'Low': 2}
        status_order = {'Pending': 0, 'In Progress': 1, 'Completed': 2}
        
        sorted_tasks = sorted(tasks, key=lambda x: (
            priority_order.get(x.get('Priority', 'Low'), 3),
            status_order.get(x.get('Status', 'Pending'), 3)
        ))
        
        try:
            with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
                if sorted_tasks:
                    writer = csv.DictWriter(f, fieldnames=['ID', 'Task', 'Priority', 'Status', 'Created'])
                    writer.writeheader()
                    writer.writerows(sorted_tasks)
                else:
                    writer = csv.writer(f)
                    writer.writerow(['ID', 'Task', 'Priority', 'Status', 'Created'])
        except Exception as e:
            print(f"Error writing CSV: {e}")

# HTML Template with CSS and JavaScript
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Task Manager</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .form-section {
            padding: 30px;
            background: #f8f9fa;
            border-bottom: 2px solid #e9ecef;
        }
        
        .form-group {
            margin-bottom: 15px;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 5px;
            font-weight: 600;
            color: #495057;
        }
        
        .form-group input, .form-group select {
            width: 100%;
            padding: 12px;
            border: 2px solid #dee2e6;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        
        .form-group input:focus, .form-group select:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .form-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
        }
        
        .btn {
            padding: 12px 30px;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            width: 100%;
        }
        
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
        }
        
        .btn-delete {
            background: #dc3545;
            color: white;
            padding: 8px 16px;
            font-size: 14px;
        }
        
        .btn-delete:hover {
            background: #c82333;
        }
        
        .tasks-section {
            padding: 30px;
        }
        
        .tasks-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }
        
        .tasks-header h2 {
            color: #495057;
        }
        
        .task-count {
            background: #667eea;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: 600;
        }
        
        .task-item {
            background: white;
            border: 2px solid #e9ecef;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 15px;
            transition: all 0.3s;
        }
        
        .task-item:hover {
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            transform: translateY(-2px);
        }
        
        .task-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }
        
        .task-title {
            font-size: 1.2em;
            font-weight: 600;
            color: #212529;
            flex: 1;
        }
        
        .task-meta {
            display: flex;
            gap: 10px;
            align-items: center;
            flex-wrap: wrap;
        }
        
        .badge {
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
        }
        
        .badge-high {
            background: #dc3545;
            color: white;
        }
        
        .badge-medium {
            background: #ffc107;
            color: #212529;
        }
        
        .badge-low {
            background: #28a745;
            color: white;
        }
        
        .badge-pending {
            background: #6c757d;
            color: white;
        }
        
        .badge-progress {
            background: #17a2b8;
            color: white;
        }
        
        .badge-completed {
            background: #28a745;
            color: white;
        }
        
        .task-footer {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-top: 10px;
            padding-top: 10px;
            border-top: 1px solid #e9ecef;
        }
        
        .task-date {
            color: #6c757d;
            font-size: 14px;
        }
        
        .task-actions {
            display: flex;
            gap: 10px;
        }
        
        .status-select {
            padding: 6px 12px;
            border: 2px solid #dee2e6;
            border-radius: 6px;
            font-size: 14px;
            cursor: pointer;
        }
        
        .empty-state {
            text-align: center;
            padding: 60px 20px;
            color: #6c757d;
        }
        
        .empty-state svg {
            width: 100px;
            height: 100px;
            margin-bottom: 20px;
            opacity: 0.3;
        }
        
        @media (max-width: 768px) {
            .form-row {
                grid-template-columns: 1fr;
            }
            
            .task-header {
                flex-direction: column;
                align-items: flex-start;
            }
            
            .task-meta {
                margin-top: 10px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Task Manager</h1>
            <p>Organize your tasks efficiently with real-time CSV storage</p>
        </div>
        
        <div class="form-section">
            <form id="taskForm">
                <div class="form-group">
                    <label for="taskInput">Task Description</label>
                    <input type="text" id="taskInput" placeholder="Enter your task..." required>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label for="prioritySelect">Priority</label>
                        <select id="prioritySelect" required>
                            <option value="High">High</option>
                            <option value="Medium" selected>Medium</option>
                            <option value="Low">Low</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label for="statusSelect">Status</label>
                        <select id="statusSelect" required>
                            <option value="Pending" selected>Pending</option>
                            <option value="In Progress">In Progress</option>
                            <option value="Completed">Completed</option>
                        </select>
                    </div>
                </div>
                <button type="submit" class="btn btn-primary">Add Task</button>
            </form>
        </div>
        
        <div class="tasks-section">
            <div class="tasks-header">
                <h2>Your Tasks</h2>
                <span class="task-count" id="taskCount">0 tasks</span>
            </div>
            <div id="tasksList"></div>
        </div>
    </div>
    
    <script>
        // Load tasks on page load
        loadTasks();
        
        // Add task form submission
        document.getElementById('taskForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const task = document.getElementById('taskInput').value;
            const priority = document.getElementById('prioritySelect').value;
            const status = document.getElementById('statusSelect').value;
            
            const response = await fetch('/add_task', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({task, priority, status})
            });
            
            if (response.ok) {
                document.getElementById('taskForm').reset();
                loadTasks();
            }
        });
        
        // Load tasks from server
        async function loadTasks() {
            const response = await fetch('/get_tasks');
            const tasks = await response.json();
            
            const tasksList = document.getElementById('tasksList');
            const taskCount = document.getElementById('taskCount');
            
            taskCount.textContent = `${tasks.length} task${tasks.length !== 1 ? 's' : ''}`;
            
            if (tasks.length === 0) {
                tasksList.innerHTML = `
                    <div class="empty-state">
                        <svg fill="currentColor" viewBox="0 0 20 20">
                            <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z"/>
                            <path fill-rule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm3 4a1 1 0 000 2h.01a1 1 0 100-2H7zm3 0a1 1 0 000 2h3a1 1 0 100-2h-3zm-3 4a1 1 0 100 2h.01a1 1 0 100-2H7zm3 0a1 1 0 100 2h3a1 1 0 100-2h-3z" clip-rule="evenodd"/>
                        </svg>
                        <h3>No tasks yet</h3>
                        <p>Add your first task to get started!</p>
                    </div>
                `;
                return;
            }
            
            tasksList.innerHTML = tasks.map(task => `
                <div class="task-item">
                    <div class="task-header">
                        <div class="task-title">${escapeHtml(task.Task)}</div>
                        <div class="task-meta">
                            <span class="badge badge-${task.Priority.toLowerCase()}">${task.Priority}</span>
                            <span class="badge badge-${getStatusClass(task.Status)}">${task.Status}</span>
                        </div>
                    </div>
                    <div class="task-footer">
                        <span class="task-date">Created: ${task.Created}</span>
                        <div class="task-actions">
                            <select class="status-select" onchange="updateStatus('${task.ID}', this.value)">
                                <option value="Pending" ${task.Status === 'Pending' ? 'selected' : ''}>Pending</option>
                                <option value="In Progress" ${task.Status === 'In Progress' ? 'selected' : ''}>In Progress</option>
                                <option value="Completed" ${task.Status === 'Completed' ? 'selected' : ''}>Completed</option>
                            </select>
                            <button class="btn btn-delete" onclick="deleteTask('${task.ID}')">Delete</button>
                        </div>
                    </div>
                </div>
            `).join('');
        }
        
        // Update task status
        async function updateStatus(id, status) {
            const response = await fetch('/update_status', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({id, status})
            });
            
            if (response.ok) {
                loadTasks();
            }
        }
        
        // Delete task
        async function deleteTask(id) {
            if (confirm('Are you sure you want to delete this task?')) {
                const response = await fetch('/delete_task', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({id})
                });
                
                if (response.ok) {
                    loadTasks();
                }
            }
        }
        
        // Helper functions
        function getStatusClass(status) {
            const classes = {
                'Pending': 'pending',
                'In Progress': 'progress',
                'Completed': 'completed'
            };
            return classes[status] || 'pending';
        }
        
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
        
        // Auto-refresh every 5 seconds
        setInterval(loadTasks, 5000);
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/add_task', methods=['POST'])
def add_task():
    data = request.json
    tasks = read_tasks()
    
    # Generate new ID
    new_id = str(len(tasks) + 1) if tasks else '1'
    
    # Create new task
    new_task = {
        'ID': new_id,
        'Task': data['task'],
        'Priority': data['priority'],
        'Status': data['status'],
        'Created': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    tasks.append(new_task)
    write_tasks(tasks)
    
    return jsonify({'success': True})

@app.route('/get_tasks', methods=['GET'])
def get_tasks():
    tasks = read_tasks()
    return jsonify(tasks)

@app.route('/update_status', methods=['POST'])
def update_status():
    data = request.json
    tasks = read_tasks()
    
    for task in tasks:
        if task['ID'] == data['id']:
            task['Status'] = data['status']
            break
    
    write_tasks(tasks)
    return jsonify({'success': True})

@app.route('/delete_task', methods=['POST'])
def delete_task():
    data = request.json
    tasks = read_tasks()
    
    tasks = [task for task in tasks if task['ID'] != data['id']]
    write_tasks(tasks)
    
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)