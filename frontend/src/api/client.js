const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

class APIClient {
  async request(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const defaultHeaders = {
      "Content-Type": "application/json",
    };

    try {
      const response = await fetch(url, {
        ...options,
        headers: { ...defaultHeaders, ...options.headers },
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || `HTTP ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`API Error: ${endpoint}`, error);
      throw error;
    }
  }

  // Board endpoints
  async getBoard(boardId) {
    return this.request(`/api/boards/${boardId}`);
  }

  async listBoards() {
    return this.request(`/api/boards/`);
  }

  async createBoard(name) {
    return this.request(`/api/boards/`, {
      method: "POST",
      body: JSON.stringify({ name }),
    });
  }

  // Task endpoints
  async createTask(taskData) {
    return this.request(`/api/tasks/`, {
      method: "POST",
      body: JSON.stringify(taskData),
    });
  }

  async getTask(taskId) {
    return this.request(`/api/tasks/${taskId}`);
  }

  async updateTask(taskId, taskData) {
    return this.request(`/api/tasks/${taskId}`, {
      method: "PUT",
      body: JSON.stringify(taskData),
    });
  }

  async deleteTask(taskId) {
    return this.request(`/api/tasks/${taskId}`, {
      method: "DELETE",
    });
  }

  async moveTask(taskId, columnId) {
    return this.request(`/api/tasks/${taskId}/move?column_id=${columnId}`, {
      method: "POST",
    });
  }

  async getTasksByBoard(boardId, priority = null) {
    let endpoint = `/api/tasks/board/${boardId}/all`;
    if (priority) {
      endpoint += `?priority=${priority}`;
    }
    return this.request(endpoint);
  }

  async getTaskSummary(boardId) {
    return this.request(`/api/tasks/board/${boardId}/summary`);
  }

  async getTasksByPriority(boardId) {
    return this.request(`/api/tasks/board/${boardId}/by-priority`);
  }

  async healthCheck() {
    return this.request(`/api/health`);
  }
}

export default new APIClient();