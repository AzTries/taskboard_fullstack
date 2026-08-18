import "../styles/FilterBar.css";

export default function FilterBar({
  selectedPriority,
  onPriorityChange,
  searchTerm,
  onSearchChange,
}) {
  return (
    <div className="filter-bar">
      <div className="filter-group">
        <label htmlFor="priority-filter">Filter by Priority:</label>
        <select
          id="priority-filter"
          value={selectedPriority || ""}
          onChange={(e) => onPriorityChange(e.target.value || null)}
          className="priority-select"
        >
          <option value="">All Priorities</option>
          <option value="High">High</option>
          <option value="Medium">Medium</option>
          <option value="Low">Low</option>
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="search-input">Search:</label>
        <input
          id="search-input"
          type="text"
          value={searchTerm}
          onChange={(e) => onSearchChange(e.target.value)}
          placeholder="Search by title..."
          className="search-input"
        />
      </div>

      {(selectedPriority || searchTerm) && (
        <button
          className="btn-clear-filters"
          onClick={() => {
            onPriorityChange(null);
            onSearchChange("");
          }}
        >
          Clear Filters
        </button>
      )}
    </div>
  );
}