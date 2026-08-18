import { useState } from "react";
import "../styles/TaskCard.css";

export default function TaskCard({
  task,
  column,
  onMoveTask,
  onUpdateTask,
  onDeleteTask,
}) {
  const [isEditing, setIsEditing] = useState(false);
  const [editedTitle, setEditedTitle] = useState(task.title);
  const [editedDescription, setEditedDescription] = useState(
    task.description || ""
  );
  const [editedPriority, setEditedPriority] = useState(task.priority);

  const handleDragStart = (e) => {
    e.dataTransfer.effectAllowed = "move";
    e.dataTransfer.setData("taskId", task.id.toString());
  };

  const handleSaveEdit = async () => {
    if (!editedTitle.trim()) {
      alert("Title cannot be empty");
      return;
    }
    await onUpdateTask(task.id, {
      title: editedTitle,
      description: editedDescription || null,
      priority: editedPriority,
    });
    setIsEditing(false);
  };

  const handleDelete = () => {
    if (confirm("Delete this task?")) {
      onDeleteTask(task.id);
    }
  };

  const getPriorityClass = () => {
    return `priority-${task.priority.toLowerCase()}`;
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  };

  if (isEditing) {
    return (
      <div className="task-card editing">
        <div className="edit-form">
          <input
            type="text"
            value={editedTitle}
            onChange={(e) => setEditedTitle(e.target.value)}
            placeholder="Task title"
            className="edit-input-title"
          />
          <textarea
            value={editedDescription}
            onChange={(e) => setEditedDescription(e.target.value)}
            placeholder="Description (optional)"
            className="edit-input-description"
          />
          <select
            value={editedPriority}
            onChange={(e) => setEditedPriority(e.target.value)}
            className="edit-select-priority"
          >
            <option value="Low">Low</option>
            <option value="Medium">Medium</option>
            <option value="High">High</option>
          </select>
          <div className="edit-actions">
            <button
              className="btn-save"
              onClick={handleSaveEdit}
            >
              Save
            </button>
            <button
              className="btn-cancel"
              onClick={() => setIsEditing(false)}
            >
              Cancel
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div
      className={`task-card ${getPriorityClass()}`}
      draggable
      onDragStart={handleDragStart}
    >
      <div className="task-header">
        <h3 className="task-title">{task.title}</h3>
        <span className={`priority-badge ${getPriorityClass()}`}>
          {task.priority}
        </span>
      </div>

      {task.description && (
        <p className="task-description">{task.description}</p>
      )}

      <div className="task-footer">
        <span className="task-date">{formatDate(task.created_at)}</span>
        <div className="task-actions">
          <button
            className="btn-icon edit"
            onClick={() => setIsEditing(true)}
            title="Edit"
          >
            ✎
          </button>
          <button
            className="btn-icon delete"
            onClick={handleDelete}
            title="Delete"
          >
            ✕
          </button>
        </div>
      </div>
    </div>
  );
}