import TaskCard from "./TaskCard";
import "../styles/Column.css";

export default function Column({
  column,
  tasks,
  onMoveTask,
  onUpdateTask,
  onDeleteTask,
}) {
  const handleDragOver = (e) => {
    e.preventDefault();
    e.currentTarget.classList.add("drag-over");
  };

  const handleDragLeave = (e) => {
    e.currentTarget.classList.remove("drag-over");
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.currentTarget.classList.remove("drag-over");

    const taskId = parseInt(e.dataTransfer.getData("taskId"));
    if (taskId) {
      onMoveTask(taskId, column.id);
    }
  };

  return (
    <div
      className="column"
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
    >
      <h2 className="column-header">
        {column.name}
        <span className="task-count">{tasks.length}</span>
      </h2>

      <div className="tasks-container">
        {tasks.length === 0 ? (
          <p className="empty-state">No tasks</p>
        ) : (
          tasks.map((task) => (
            <TaskCard
              key={task.id}
              task={task}
              column={column}
              onMoveTask={onMoveTask}
              onUpdateTask={onUpdateTask}
              onDeleteTask={onDeleteTask}
            />
          ))
        )}
      </div>
    </div>
  );
}