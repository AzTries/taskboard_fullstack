import { useState, useEffect } from "react";
import Column from "./Column";
import FilterBar from "./FilterBar";
import TaskForm from "./TaskForm";
import apiClient from "../api/client";
import "../styles/Board.css";

export default function Board() {
  const [board, setBoard] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [filteredTasks, setFilteredTasks] = useState([]);
  const [selectedPriority, setSelectedPriority] = useState(null);
  const [searchTerm, setSearchTerm] = useState("");
  const [showTaskForm, setShowTaskForm] = useState(false);
  const [selectedColumn, setSelectedColumn] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(true);

  const BOARD_ID = 1; // Default board from seed data

  // Fetch board on mount
  useEffect(() => {
    fetchBoard();
  }, []);

  // Apply filters when tasks, priority, or search changes
  useEffect(() => {
    applyFilters();
  }, [tasks, selectedPriority, searchTerm]);

  const fetchBoard = async () => {
    try {
      setLoading(true);
      setError(null);
      const boardData = await apiClient.getBoard(BOARD_ID);
      setBoard(boardData);

      // Fetch all tasks for the board
      const allTasks = await apiClient.getTasksByBoard(BOARD_ID);
      setTasks(allTasks);
    } catch (err) {
      setError(`Failed to load board: ${err.message}`);
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const applyFilters = () => {
    let filtered = [...tasks];

    // Filter by priority
    if (selectedPriority) {
      filtered = filtered.filter((task) => task.priority === selectedPriority);
    }

    // Filter by search term (title)
    if (searchTerm.trim()) {
      const lowerSearch = searchTerm.toLowerCase();
      filtered = filtered.filter((task) =>
        task.title.toLowerCase().includes(lowerSearch)
      );
    }

    setFilteredTasks(filtered);
  };

  const handleCreateTask = async (taskData) => {
    try {
      setError(null);
      const newTask = await apiClient.createTask({
        ...taskData,
        column_id: selectedColumn,
      });
      setTasks([...tasks, newTask]);
      setShowTaskForm(false);
    } catch (err) {
      setError(`Failed to create task: ${err.message}`);
      console.error(err);
    }
  };

  const handleMoveTask = async (taskId, columnId) => {
    try {
      setError(null);
      const updatedTask = await apiClient.moveTask(taskId, columnId);
      setTasks(
        tasks.map((task) => (task.id === taskId ? updatedTask : task))
      );
    } catch (err) {
      setError(`Failed to move task: ${err.message}`);
      console.error(err);
    }
  };

  const handleUpdateTask = async (taskId, taskData) => {
    try {
      setError(null);
      const updatedTask = await apiClient.updateTask(taskId, taskData);
      setTasks(
        tasks.map((task) => (task.id === taskId ? updatedTask : task))
      );
    } catch (err) {
      setError(`Failed to update task: ${err.message}`);
      console.error(err);
    }
  };

  const handleDeleteTask = async (taskId) => {
    try {
      setError(null);
      await apiClient.deleteTask(taskId);
      setTasks(tasks.filter((task) => task.id !== taskId));
    } catch (err) {
      setError(`Failed to delete task: ${err.message}`);
      console.error(err);
    }
  };

  if (loading) {
    return <div className="board-container"><p>Loading board...</p></div>;
  }

  if (!board) {
    return <div className="board-container"><p>Failed to load board</p></div>;
  }

  return (
    <div className="board-container">
      <h1>TaskFlow — {board.name}</h1>

      {error && <div className="error-banner">{error}</div>}

      <FilterBar
        selectedPriority={selectedPriority}
        onPriorityChange={setSelectedPriority}
        searchTerm={searchTerm}
        onSearchChange={setSearchTerm}
      />

      <button
        className="btn-create-task"
        onClick={() => {
          setSelectedColumn(board.columns[0]?.id);
          setShowTaskForm(true);
        }}
      >
        + New Task
      </button>

      {showTaskForm && (
        <TaskForm
          columnId={selectedColumn}
          onClose={() => setShowTaskForm(false)}
          onSubmit={handleCreateTask}
        />
      )}

      <div className="board">
        {board.columns.sort((a, b) => a.position - b.position).map((column) => (
          <Column
            key={column.id}
            column={column}
            tasks={filteredTasks.filter((task) => task.column_id === column.id)}
            onMoveTask={handleMoveTask}
            onUpdateTask={handleUpdateTask}
            onDeleteTask={handleDeleteTask}
          />
        ))}
      </div>
    </div>
  );
}