<?php
// attendance.php – display and filter Attendance.csv

// Configuration
$csvFile = 'Attendance.csv';

// Columns to exclude from filter inputs (they still show in table)
$excludeFromFilter = ['Department', 'Level'];

// Get filter parameters from GET (dynamic for any column)
$filters = [];
foreach ($_GET as $key => $value) {
    if (strpos($key, 'filter_') === 0) {
        $filters[substr($key, 7)] = trim($value);
    }
}

// Read CSV into array with associative keys from header
$rows = [];
$header = [];
if (($handle = fopen($csvFile, 'r')) !== false) {
    $header = fgetcsv($handle);
    $header = array_map('trim', $header);
    while (($data = fgetcsv($handle)) !== false) {
        if (count($data) == count($header)) {
            $row = [];
            foreach ($header as $idx => $colName) {
                $row[$colName] = $data[$idx];
            }
            $rows[] = $row;
        }
    }
    fclose($handle);
} else {
    die("Error: Could not open $csvFile. Please check the file exists and is readable.");
}

// Apply filters (case-insensitive partial match)
$filtered = array_filter($rows, function($row) use ($filters) {
    foreach ($filters as $col => $value) {
        if ($value !== '' && isset($row[$col])) {
            if (stripos($row[$col], $value) === false) {
                return false;
            }
        }
    }
    return true;
});

$displayRows = (empty($filters)) ? $rows : $filtered;
$total = count($rows);
$shown = count($displayRows);

// Build filter inputs – skip excluded columns
$filterableColumns = array_filter($header, function($col) use ($excludeFromFilter) {
    return !empty($col) && !in_array($col, $excludeFromFilter);
});
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Attendance Records</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f4f7fc; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; background: #fff; padding: 25px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); overflow-x: auto; }
        h1 { color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }
        .info { margin: 15px 0; color: #555; }
        .info strong { color: #2c3e50; }
        .filter-form { background: #f8f9fa; padding: 15px 20px; border-radius: 8px; margin-bottom: 25px; display: flex; flex-wrap: wrap; gap: 15px; align-items: flex-end; }
        .filter-form div { display: flex; flex-direction: column; }
        .filter-form label { font-weight: 600; font-size: 0.9em; margin-bottom: 4px; color: #34495e; }
        .filter-form input { padding: 8px 12px; border: 1px solid #ccc; border-radius: 6px; min-width: 120px; }
        .filter-form button { padding: 8px 20px; background: #3498db; color: white; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; }
        .filter-form button:hover { background: #2980b9; }
        .filter-form .clear { background: #95a5a6; }
        .filter-form .clear:hover { background: #7f8c8d; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; }
        th { background: #3498db; color: white; padding: 12px 8px; text-align: left; white-space: nowrap; }
        td { padding: 10px 8px; border-bottom: 1px solid #ddd; }
        tr:hover { background: #f1f9ff; }
        .no-records { padding: 20px; text-align: center; color: #888; font-style: italic; }
        .badge { background: #e67e22; color: white; padding: 2px 10px; border-radius: 20px; font-size: 0.85em; }
        .status-present { color: #27ae60; font-weight: bold; }
        .status-absent { color: #e74c3c; font-weight: bold; }
    </style>
</head>
<body>
<div class="container">
    <h1>📋 Attendance Records</h1>
    <div class="info">
        <strong>Total records:</strong> <?= $total ?> &nbsp;|&nbsp; 
        <strong>Displayed:</strong> <?= $shown ?>
        <?php if ($shown < $total): ?>
            <span class="badge">filtered</span>
        <?php endif; ?>
    </div>

    <!-- Filter Form – only non‑excluded columns -->
    <form method="GET" class="filter-form">
        <?php foreach ($filterableColumns as $col): ?>
        <div>
            <label for="filter_<?= htmlspecialchars($col) ?>"><?= htmlspecialchars($col) ?></label>
            <input type="text" name="filter_<?= htmlspecialchars($col) ?>" id="filter_<?= htmlspecialchars($col) ?>" 
                   placeholder="Search <?= htmlspecialchars($col) ?>..." 
                   value="<?= isset($filters[$col]) ? htmlspecialchars($filters[$col]) : '' ?>">
        </div>
        <?php endforeach; ?>
        <div>
            <button type="submit">🔍 Filter</button>
            <a href="?" style="display:inline-block; margin-top:5px;"><button type="button" class="clear">Clear</button></a>
        </div>
    </form>

    <!-- Table – all columns displayed -->
    <?php if (empty($displayRows)): ?>
        <div class="no-records">No matching records found.</div>
    <?php else: ?>
        <table>
            <thead>
                <tr>
                    <th>#</th>
                    <?php foreach ($header as $col): ?>
                    <th><?= htmlspecialchars($col) ?></th>
                    <?php endforeach; ?>
                </tr>
            </thead>
            <tbody>
                <?php $counter = 1; foreach ($displayRows as $row): ?>
                <tr>
                    <td><?= $counter++ ?></td>
                    <?php foreach ($header as $col): ?>
                    <td>
                        <?php 
                            $value = $row[$col] ?? '';
                            if ($col == 'Status') {
                                $class = strtolower($value) == 'present' ? 'status-present' : (strtolower($value) == 'absent' ? 'status-absent' : '');
                                echo '<span class="' . $class . '">' . htmlspecialchars($value) . '</span>';
                            } else {
                                echo htmlspecialchars($value);
                            }
                        ?>
                    </td>
                    <?php endforeach; ?>
                </tr>
                <?php endforeach; ?>
            </tbody>
        </table>
    <?php endif; ?>
</div>
</body>
</html>