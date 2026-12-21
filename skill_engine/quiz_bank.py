import random
from skill_engine.roles import JOB_ROLES

# Rich, placement-oriented MCQ bank covering all 14 role skills + Aptitude + Communication.
# Each question: id, skill, difficulty, question, options (4), answer (0-based index), explanation.
QUIZ_BANK: list[dict] = [
    # ---------- Python ----------
    {
        "id": "py-1", "skill": "Python", "difficulty": "Easy",
        "question": "Which built-in Python data type is ordered, immutable, and allows duplicate elements?",
        "options": ["list", "set", "tuple", "dict"],
        "answer": 2,
        "explanation": "Tuples preserve insertion order, allow duplicates, and cannot be modified after creation."
    },
    {
        "id": "py-2", "skill": "Python", "difficulty": "Easy",
        "question": "What is the output of `len({1, 2, 2, 3, 3, 3})` in Python?",
        "options": ["6", "3", "2", "Raises TypeError"],
        "answer": 1,
        "explanation": "Sets automatically store only unique elements, so `{1, 2, 3}` has length 3."
    },
    {
        "id": "py-3", "skill": "Python", "difficulty": "Medium",
        "question": "What does a Python generator function use to produce values lazily one at a time?",
        "options": ["return", "yield", "emit", "async"],
        "answer": 1,
        "explanation": "`yield` pauses the function state and resumes on the next iteration, saving memory."
    },
    {
        "id": "py-4", "skill": "Python", "difficulty": "Medium",
        "question": "Which of these correctly handles mutable default argument bugs in Python functions?",
        "options": [
            "def f(items=[]): items.append(1)",
            "def f(items=None): items = [] if items is None else items",
            "def f(items=list()): return items",
            "def f(items=()): items.append(1)"
        ],
        "answer": 1,
        "explanation": "Default arguments are evaluated once at definition time; use `None` as a sentinel instead of `[]`."
    },
    {
        "id": "py-5", "skill": "Python", "difficulty": "Hard",
        "question": "What is the average time complexity of checking `key in my_dict` in Python?",
        "options": ["O(n)", "O(log n)", "O(1)", "O(n log n)"],
        "answer": 2,
        "explanation": "Python dictionaries are implemented as hash tables, giving O(1) average-case membership lookup."
    },

    # ---------- SQL ----------
    {
        "id": "sql-1", "skill": "SQL", "difficulty": "Easy",
        "question": "Which SQL clause is used to filter aggregated groups created by `GROUP BY`?",
        "options": ["WHERE", "HAVING", "ORDER BY", "DISTINCT"],
        "answer": 1,
        "explanation": "`WHERE` filters rows before grouping; `HAVING` filters grouped aggregates afterward."
    },
    {
        "id": "sql-2", "skill": "SQL", "difficulty": "Easy",
        "question": "Which JOIN returns all rows from the left table and matching rows from the right table (or NULL if unmatched)?",
        "options": ["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "CROSS JOIN"],
        "answer": 1,
        "explanation": "A LEFT (OUTER) JOIN keeps every row from the left table regardless of whether a match exists."
    },
    {
        "id": "sql-3", "skill": "SQL", "difficulty": "Medium",
        "question": "Which window function assigns consecutive ranks with NO gaps when two rows tie?",
        "options": ["ROW_NUMBER()", "RANK()", "DENSE_RANK()", "NTILE()"],
        "answer": 2,
        "explanation": "`DENSE_RANK()` gives tied rows the same rank and does not skip the next rank number."
    },
    {
        "id": "sql-4", "skill": "SQL", "difficulty": "Medium",
        "question": "What is the primary purpose of a Common Table Expression (`WITH cte AS (...)`)?",
        "options": [
            "Permanently store a new table on disk",
            "Create a temporary named result set to improve query readability",
            "Bypass database foreign key constraints",
            "Replace primary keys on large tables"
        ],
        "answer": 1,
        "explanation": "CTEs make complex multi-step queries cleaner, modular, and support recursion."
    },
    {
        "id": "sql-5", "skill": "SQL", "difficulty": "Hard",
        "question": "Which index type is typically used by MySQL InnoDB to speed up range queries (`BETWEEN`, `>`, `<`)?",
        "options": ["B-Tree index", "Hash-only index", "Full-text stopword list", "Foreign key constraint"],
        "answer": 0,
        "explanation": "B-Tree indexes keep keys sorted, making both equality and range lookups very efficient."
    },

    # ---------- Excel ----------
    {
        "id": "xl-1", "skill": "Excel", "difficulty": "Easy",
        "question": "Which Excel feature lets you quickly summarize, group, and slice large tabular datasets without writing formulas?",
        "options": ["Conditional Formatting", "Pivot Table", "Goal Seek", "Data Validation"],
        "answer": 1,
        "explanation": "Pivot Tables dynamically aggregate and reorganize data by rows, columns, values, and filters."
    },
    {
        "id": "xl-2", "skill": "Excel", "difficulty": "Easy",
        "question": "In Excel, what does locking a cell reference as `$A$1` do when you copy the formula down?",
        "options": [
            "Protects the sheet with a password",
            "Turns it into an absolute reference that stays fixed at A1",
            "Rounds the value in A1 to the nearest dollar",
            "Hides the formula from other users"
        ],
        "answer": 1,
        "explanation": "The `$` symbol fixes both the column (`$A`) and row (`$1`) during formula autofill."
    },
    {
        "id": "xl-3", "skill": "Excel", "difficulty": "Medium",
        "question": "Why is `XLOOKUP` generally preferred over `VLOOKUP`?",
        "options": [
            "It only works on sorted data",
            "It can look left or right and returns a custom message if not found",
            "It requires column index numbers",
            "It cannot handle exact matches"
        ],
        "answer": 1,
        "explanation": "`XLOOKUP` searches any direction, defaults to exact match, and supports an `if_not_found` argument."
    },
    {
        "id": "xl-4", "skill": "Excel", "difficulty": "Medium",
        "question": "Which Excel function sums values that meet MULTIPLE conditions simultaneously?",
        "options": ["SUMIF", "SUMIFS", "COUNTIF", "AVERAGEA"],
        "answer": 1,
        "explanation": "`SUMIFS` evaluates multiple criteria ranges before summing matching cells."
    },
    {
        "id": "xl-5", "skill": "Excel", "difficulty": "Hard",
        "question": "Which tool is best in Excel for automating repeatable data cleaning steps across monthly CSV imports?",
        "options": ["Sparklines", "Power Query", "Freeze Panes", "Format Painter"],
        "answer": 1,
        "explanation": "Power Query records repeatable ETL transformations that refresh with a single click."
    },

    # ---------- Statistics ----------
    {
        "id": "stat-1", "skill": "Statistics", "difficulty": "Easy",
        "question": "Which measure of central tendency is LEAST affected by extreme outliers?",
        "options": ["Mean", "Median", "Range", "Variance"],
        "answer": 1,
        "explanation": "The median depends only on the middle position(s), making it robust to skewed outliers."
    },
    {
        "id": "stat-2", "skill": "Statistics", "difficulty": "Easy",
        "question": "A Pearson correlation coefficient of `r = -0.92` between two variables indicates:",
        "options": [
            "No relationship",
            "A weak positive linear relationship",
            "A strong negative linear relationship",
            "A guaranteed causal effect"
        ],
        "answer": 2,
        "explanation": "Values near -1 represent a strong inverse linear relationship (not necessarily causation)."
    },
    {
        "id": "stat-3", "skill": "Statistics", "difficulty": "Medium",
        "question": "In hypothesis testing, if `p-value = 0.018` and significance level `alpha = 0.05`, you should:",
        "options": [
            "Fail to reject the null hypothesis",
            "Reject the null hypothesis",
            "Conclude the null hypothesis is 100% false",
            "Discard the dataset immediately"
        ],
        "answer": 1,
        "explanation": "When `p <= alpha`, the result is statistically significant, so we reject the null hypothesis."
    },
    {
        "id": "stat-4", "skill": "Statistics", "difficulty": "Medium",
        "question": "What does the Central Limit Theorem (CLT) state?",
        "options": [
            "Every raw dataset is normally distributed",
            "Sampling distribution of the mean approaches normality as sample size grows",
            "Variance always equals zero for large samples",
            "Outliers disappear when taking ratios"
        ],
        "answer": 1,
        "explanation": "For sufficiently large random samples, sample means approximate a normal distribution regardless of population shape."
    },
    {
        "id": "stat-5", "skill": "Statistics", "difficulty": "Hard",
        "question": "In classification, which metric is most critical when missing a true positive (False Negative) is very costly?",
        "options": ["Recall (Sensitivity)", "Specificity", "Training Loss", "R-squared"],
        "answer": 0,
        "explanation": "Recall = TP / (TP + FN), so maximizing recall minimizes missed positive cases."
    },

    # ---------- Power BI ----------
    {
        "id": "pbi-1", "skill": "Power BI", "difficulty": "Easy",
        "question": "What is the formula language used to create custom measures and calculated columns in Power BI?",
        "options": ["SQL-X", "DAX", "MQL", "VBA"],
        "answer": 1,
        "explanation": "DAX (Data Analysis Expressions) powers measures, KPIs, and time-intelligence calculations in Power BI."
    },
    {
        "id": "pbi-2", "skill": "Power BI", "difficulty": "Easy",
        "question": "Which data modeling schema is generally recommended for optimal performance in Power BI?",
        "options": ["Single massive flat table", "Star schema", "Unlinked spreadsheets", "Circular many-to-many web"],
        "answer": 1,
        "explanation": "A Star schema (central fact table + dimension tables) keeps filters fast and DAX simple."
    },
    {
        "id": "pbi-3", "skill": "Power BI", "difficulty": "Medium",
        "question": "In Power BI, what is the key difference between a Measure and a Calculated Column?",
        "options": [
            "Measures are evaluated dynamically at query/filter time; calculated columns are stored row-by-row",
            "Measures cannot use SUM or AVERAGE",
            "Calculated columns only work on DirectQuery",
            "There is no difference"
        ],
        "answer": 0,
        "explanation": "Measures respond dynamically to slicers/visual filters and avoid bloating model RAM."
    },
    {
        "id": "pbi-4", "skill": "Power BI", "difficulty": "Medium",
        "question": "Which DAX function is essential for modifying filter context inside a measure?",
        "options": ["FILTER_ONLY()", "CALCULATE()", "MERGE()", "RESHAPE()"],
        "answer": 1,
        "explanation": "`CALCULATE()` evaluates an expression in a modified filter context and is the core of DAX."
    },
    {
        "id": "pbi-5", "skill": "Power BI", "difficulty": "Hard",
        "question": "Which Power BI feature restricts what rows of data a specific viewer can see based on their user role?",
        "options": ["Bookmarks", "Row-Level Security (RLS)", "Tooltips", "Themes"],
        "answer": 1,
        "explanation": "RLS applies DAX filter rules per role so users only view authorized records."
    },

    # ---------- OOP ----------
    {
        "id": "oop-1", "skill": "OOP", "difficulty": "Easy",
        "question": "Which OOP principle bundles data and the methods operating on it inside a class while restricting direct access?",
        "options": ["Polymorphism", "Encapsulation", "Overloading", "Compilation"],
        "answer": 1,
        "explanation": "Encapsulation hides internal state and exposes safe public interfaces."
    },
    {
        "id": "oop-2", "skill": "OOP", "difficulty": "Easy",
        "question": "Which principle allows subclasses to share behavior from a parent class while overriding specific methods?",
        "options": ["Inheritance", "Serialization", "Normalization", "Fragmentation"],
        "answer": 0,
        "explanation": "Inheritance promotes code reuse and establishes an 'is-a' relationship between classes."
    },
    {
        "id": "oop-3", "skill": "OOP", "difficulty": "Medium",
        "question": "What does the 'S' stand for in SOLID design principles?",
        "options": ["Static Typing", "Single Responsibility Principle", "Sequential Inheritance", "Structured Output"],
        "answer": 1,
        "explanation": "A class should have one, and only one, reason to change."
    },
    {
        "id": "oop-4", "skill": "OOP", "difficulty": "Medium",
        "question": "In Python, which method is used to represent an object cleanly for developers when debugging?",
        "options": ["__init__", "__repr__", "__del__", "__exit__"],
        "answer": 1,
        "explanation": "`__repr__` provides an unambiguous representation of an object, useful in logs and REPLs."
    },
    {
        "id": "oop-5", "skill": "OOP", "difficulty": "Hard",
        "question": "Why is composition ('has-a') often preferred over deep inheritance ('is-a')?",
        "options": [
            "It prevents using classes altogether",
            "It reduces tight coupling and makes behavior easier to swap at runtime",
            "It disables polymorphism",
            "It makes every method global"
        ],
        "answer": 1,
        "explanation": "Composition keeps designs flexible and avoids brittle parent-class hierarchies."
    },

    # ---------- Flask ----------
    {
        "id": "fl-1", "skill": "Flask", "difficulty": "Easy",
        "question": "Which template engine does Flask use by default to render HTML views?",
        "options": ["Handlebars", "Jinja2", "EJS", "Blade"],
        "answer": 1,
        "explanation": "Flask integrates Jinja2 for dynamic template inheritance, loops, and auto-escaping."
    },
    {
        "id": "fl-2", "skill": "Flask", "difficulty": "Easy",
        "question": "Which HTTP method should be used when creating a new resource via a REST API endpoint?",
        "options": ["GET", "POST", "HEAD", "OPTIONS"],
        "answer": 1,
        "explanation": "POST submits new data to create a resource on the server."
    },
    {
        "id": "fl-3", "skill": "Flask", "difficulty": "Medium",
        "question": "Why must `app.secret_key` be set to use Flask `session` and `flash()`?",
        "options": [
            "To connect to MySQL",
            "To cryptographically sign session cookies and prevent tampering",
            "To enable CSS stylesheets",
            "To speed up HTML parsing"
        ],
        "answer": 1,
        "explanation": "Flask signs client-side session cookies using `secret_key` so users cannot forge session data."
    },
    {
        "id": "fl-4", "skill": "Flask", "difficulty": "Medium",
        "question": "Which Flask function safely builds URLs from a view function name instead of hardcoding paths?",
        "options": ["make_path()", "url_for()", "route_link()", "build_href()"],
        "answer": 1,
        "explanation": "`url_for('endpoint_name')` stays accurate even if route URLs change later."
    },
    {
        "id": "fl-5", "skill": "Flask", "difficulty": "Hard",
        "question": "What HTTP status code should a protected Flask API return when an unauthenticated user requests it?",
        "options": ["200 OK", "304 Not Modified", "401 Unauthorized", "502 Bad Gateway"],
        "answer": 2,
        "explanation": "401 indicates missing or invalid authentication; 403 indicates authenticated but forbidden access."
    },

    # ---------- Git ----------
    {
        "id": "git-1", "skill": "Git", "difficulty": "Easy",
        "question": "Which Git command stages modified files for the next commit?",
        "options": ["git push", "git add", "git clone", "git fetch"],
        "answer": 1,
        "explanation": "`git add` moves changes from the working directory into the staging area (index)."
    },
    {
        "id": "git-2", "skill": "Git", "difficulty": "Easy",
        "question": "Which command creates a new branch and immediately switches to it?",
        "options": ["git switch -c feature", "git commit -b feature", "git merge -n feature", "git tag feature"],
        "answer": 0,
        "explanation": "`git switch -c <branch>` (or `git checkout -b <branch>`) creates and switches in one step."
    },
    {
        "id": "git-3", "skill": "Git", "difficulty": "Medium",
        "question": "What is the key difference between `git fetch` and `git pull`?",
        "options": [
            "fetch deletes local branches",
            "fetch downloads remote changes without merging; pull fetches and integrates them",
            "pull only works on private repos",
            "There is no difference"
        ],
        "answer": 1,
        "explanation": "`git fetch` updates remote-tracking refs safely so you can inspect diffs before merging."
    },
    {
        "id": "git-4", "skill": "Git", "difficulty": "Medium",
        "question": "Which command temporarily saves uncommitted working changes so you can switch branches cleanly?",
        "options": ["git stash", "git archive", "git blame", "git init"],
        "answer": 0,
        "explanation": "`git stash` shelves tracked changes and lets you restore them later with `git stash pop`."
    },
    {
        "id": "git-5", "skill": "Git", "difficulty": "Hard",
        "question": "Which command safely undoes a published commit on a shared branch by creating a new inverse commit?",
        "options": ["git reset --hard", "git revert", "git clean -fd", "git push --force"],
        "answer": 1,
        "explanation": "`git revert` preserves shared commit history, making it safe for collaborative branches."
    },

    # ---------- NumPy ----------
    {
        "id": "np-1", "skill": "NumPy", "difficulty": "Easy",
        "question": "Why are NumPy arrays significantly faster than standard Python lists for numerical math?",
        "options": [
            "They store heterogeneous objects in linked lists",
            "They use contiguous typed memory and vectorized C-level operations",
            "They automatically run in the browser",
            "They skip floating-point arithmetic"
        ],
        "answer": 1,
        "explanation": "Contiguous homogeneous memory enables SIMD/C-level vectorized operations with minimal overhead."
    },
    {
        "id": "np-2", "skill": "NumPy", "difficulty": "Easy",
        "question": "What does `arr.shape` return for a 2D NumPy array with 4 rows and 3 columns?",
        "options": ["(3, 4)", "(4, 3)", "12", "[4, 3, 1]"],
        "answer": 1,
        "explanation": "`shape` returns `(rows, columns)`, so 4 rows by 3 columns is `(4, 3)`."
    },
    {
        "id": "np-3", "skill": "NumPy", "difficulty": "Medium",
        "question": "What is 'broadcasting' in NumPy?",
        "options": [
            "Sending arrays over HTTP",
            "Automatically expanding compatible shapes during element-wise operations",
            "Converting arrays into JSON",
            "Flattening every matrix to 1D"
        ],
        "answer": 1,
        "explanation": "Broadcasting lets arrays of compatible shapes (e.g., `(4, 3)` + `(3,)`) operate without copying memory."
    },
    {
        "id": "np-4", "skill": "NumPy", "difficulty": "Medium",
        "question": "In `np.mean(mat, axis=0)`, along which direction is the mean computed?",
        "options": ["Across columns (one mean per row)", "Down rows (one mean per column)", "Only the diagonal", "Flattened scalar"],
        "answer": 1,
        "explanation": "`axis=0` collapses the row dimension, returning the mean of each column."
    },
    {
        "id": "np-5", "skill": "NumPy", "difficulty": "Hard",
        "question": "Which statement about basic slicing (`b = a[1:4]`) in NumPy is TRUE?",
        "options": [
            "It always returns an independent deep copy",
            "It returns a view sharing memory with `a`",
            "It converts integers to strings",
            "It requires `copy=False` to avoid SyntaxError"
        ],
        "answer": 1,
        "explanation": "Modifying a NumPy slice view modifies the underlying array unless you explicitly call `.copy()`."
    },

    # ---------- Pandas ----------
    {
        "id": "pd-1", "skill": "Pandas", "difficulty": "Easy",
        "question": "Which Pandas method displays column names, non-null counts, data types, and memory usage?",
        "options": ["df.describe()", "df.info()", "df.head()", "df.shape()"],
        "answer": 1,
        "explanation": "`df.info()` gives a concise structural summary including missing values and dtypes."
    },
    {
        "id": "pd-2", "skill": "Pandas", "difficulty": "Easy",
        "question": "Which indexer selects rows and columns by explicit LABELS in Pandas?",
        "options": ["df.iloc", "df.loc", "df.ix", "df.at_pos"],
        "answer": 1,
        "explanation": "`loc` is label-based; `iloc` is integer-position-based."
    },
    {
        "id": "pd-3", "skill": "Pandas", "difficulty": "Medium",
        "question": "Which function combines two DataFrames based on a common key column, similar to a SQL JOIN?",
        "options": ["pd.merge()", "pd.split()", "pd.pivot_only()", "pd.factorize()"],
        "answer": 0,
        "explanation": "`pd.merge()` supports inner, left, right, and outer joins on key columns."
    },
    {
        "id": "pd-4", "skill": "Pandas", "difficulty": "Medium",
        "question": "What does `df.groupby('role')['salary'].agg(['mean', 'count'])` return?",
        "options": [
            "A single scalar number",
            "Average salary and record count for each role",
            "Only roles with missing salaries",
            "A sorted list of unique roles"
        ],
        "answer": 1,
        "explanation": "`groupby().agg()` computes multiple summary statistics per group cleanly."
    },
    {
        "id": "pd-5", "skill": "Pandas", "difficulty": "Hard",
        "question": "Why should you avoid calling `df.iterrows()` on very large DataFrames?",
        "options": [
            "It only reads the first 10 rows",
            "Row-by-row Python iteration is slow compared to vectorized operations",
            "It deletes duplicate rows silently",
            "It crashes on float columns"
        ],
        "answer": 1,
        "explanation": "Vectorized column operations run in C/NumPy and are orders of magnitude faster than Python loops."
    },

    # ---------- Scikit-learn ----------
    {
        "id": "sk-1", "skill": "Scikit-learn", "difficulty": "Easy",
        "question": "Why do we split data into training and test sets before fitting a model?",
        "options": [
            "To double the dataset size",
            "To measure how well the model generalizes to unseen data",
            "To remove all categorical columns",
            "Because `fit()` rejects more than 80% of rows"
        ],
        "answer": 1,
        "explanation": "Evaluating on held-out test data detects overfitting and measures real-world performance."
    },
    {
        "id": "sk-2", "skill": "Scikit-learn", "difficulty": "Easy",
        "question": "Which parameter in `train_test_split()` preserves the original class proportions in both splits?",
        "options": ["shuffle=False", "stratify=y", "balance=True", "copy=True"],
        "answer": 1,
        "explanation": "`stratify=y` ensures train and test sets have matching target class ratios."
    },
    {
        "id": "sk-3", "skill": "Scikit-learn", "difficulty": "Medium",
        "question": "What major mistake does wrapping `StandardScaler` inside a `Pipeline` help prevent?",
        "options": [
            "Missing imports",
            "Data leakage from the test/validation set during scaling",
            "Syntax errors in JSON",
            "Slow disk writes"
        ],
        "answer": 1,
        "explanation": "A Pipeline fits the scaler strictly on each training fold before transforming validation/test data."
    },
    {
        "id": "sk-4", "skill": "Scikit-learn", "difficulty": "Medium",
        "question": "Which metric summarizes a binary classifier's ranking ability across all probability thresholds?",
        "options": ["Mean Absolute Error", "ROC-AUC", "Inertia", "Silhouette Score"],
        "answer": 1,
        "explanation": "ROC-AUC measures the trade-off between True Positive Rate and False Positive Rate across thresholds."
    },
    {
        "id": "sk-5", "skill": "Scikit-learn", "difficulty": "Hard",
        "question": "If a model gets 99% accuracy on training data but 68% on validation data, it is experiencing:",
        "options": ["Underfitting (high bias)", "Overfitting (high variance)", "Perfect calibration", "Label encoding"],
        "answer": 1,
        "explanation": "A huge train-validation gap indicates overfitting; regularization, pruning, or more data can help."
    },

    # ---------- DSA ----------
    {
        "id": "dsa-1", "skill": "DSA", "difficulty": "Easy",
        "question": "Which data structure follows the LIFO (Last-In, First-Out) principle?",
        "options": ["Queue", "Stack", "Min-Heap", "Hash Map"],
        "answer": 1,
        "explanation": "A stack pushes and pops from the same top end (LIFO), used in DFS and recursion call stacks."
    },
    {
        "id": "dsa-2", "skill": "DSA", "difficulty": "Easy",
        "question": "What is the worst-case time complexity of Binary Search on a sorted array of size `n`?",
        "options": ["O(1)", "O(log n)", "O(n)", "O(n^2)"],
        "answer": 1,
        "explanation": "Binary search halves the search space at each step, yielding O(log n) worst-case time."
    },
    {
        "id": "dsa-3", "skill": "DSA", "difficulty": "Medium",
        "question": "Which traversal algorithm is best for finding the shortest path in an UNWEIGHTED graph?",
        "options": ["Depth-First Search (DFS)", "Breadth-First Search (BFS)", "Preorder Traversal", "QuickSort"],
        "answer": 1,
        "explanation": "BFS explores vertices level by level, guaranteeing the minimum edge count path."
    },
    {
        "id": "dsa-4", "skill": "DSA", "difficulty": "Medium",
        "question": "Which technique avoids recomputing overlapping subproblems in Dynamic Programming?",
        "options": ["Bit shifting", "Memoization or tabulation", "Random pivoting", "Bubble swapping"],
        "answer": 1,
        "explanation": "Caching subproblem answers turns exponential recursion into polynomial-time DP."
    },
    {
        "id": "dsa-5", "skill": "DSA", "difficulty": "Hard",
        "question": "Which algorithmic pattern finds the maximum sum subarray of fixed length `k` in O(n) time?",
        "options": ["Sliding Window", "Brute-force triple loop", "Backtracking", "Merge Sort"],
        "answer": 0,
        "explanation": "Sliding window adds the incoming element and removes the outgoing element in O(1) per step."
    },

    # ---------- HTML/CSS ----------
    {
        "id": "web-1", "skill": "HTML/CSS", "difficulty": "Easy",
        "question": "Which HTML5 tag best represents the primary navigation links of a page?",
        "options": ["<div class='top'>", "<nav>", "<section>", "<aside>"],
        "answer": 1,
        "explanation": "Semantic `<nav>` improves accessibility for screen readers and SEO structure."
    },
    {
        "id": "web-2", "skill": "HTML/CSS", "difficulty": "Easy",
        "question": "In CSS Flexbox, which property aligns flex items along the MAIN axis?",
        "options": ["align-items", "justify-content", "grid-template-columns", "float"],
        "answer": 1,
        "explanation": "`justify-content` controls spacing along the main axis; `align-items` controls the cross axis."
    },
    {
        "id": "web-3", "skill": "HTML/CSS", "difficulty": "Medium",
        "question": "What does `box-sizing: border-box` change about an element's layout calculation?",
        "options": [
            "Removes all borders",
            "Includes padding and border inside the declared width and height",
            "Centers the element automatically",
            "Hides overflow scrollbars"
        ],
        "answer": 1,
        "explanation": "`border-box` makes responsive layouts predictable because padding won't push width past 100%."
    },
    {
        "id": "web-4", "skill": "HTML/CSS", "difficulty": "Medium",
        "question": "Which layout system is specifically designed for TWO-DIMENSIONAL (rows AND columns) layouts?",
        "options": ["CSS Grid", "CSS Float", "Inline-block", "Position absolute"],
        "answer": 0,
        "explanation": "CSS Grid excels at 2D page layouts; Flexbox is ideal for 1D rows or columns."
    },
    {
        "id": "web-5", "skill": "HTML/CSS", "difficulty": "Hard",
        "question": "Which CSS selector has the HIGHEST specificity?",
        "options": [".card .title", "div > h2", "#hero-title", "section h2:hover"],
        "answer": 2,
        "explanation": "An ID selector (`#hero-title`) carries specificity (1,0,0), outweighing classes and element selectors."
    },

    # ---------- JavaScript ----------
    {
        "id": "js-1", "skill": "JavaScript", "difficulty": "Easy",
        "question": "What is the key difference between `===` and `==` in JavaScript?",
        "options": [
            "`===` compares both value AND type without coercion",
            "`==` is strictly faster and ignores strings",
            "`===` assigns values to constants",
            "There is no difference"
        ],
        "answer": 0,
        "explanation": "Strict equality (`===`) prevents unexpected bugs like `'5' == 5` evaluating to true."
    },
    {
        "id": "js-2", "skill": "JavaScript", "difficulty": "Easy",
        "question": "Which keyword declares a block-scoped variable whose reference CANNOT be reassigned?",
        "options": ["var", "let", "const", "global"],
        "answer": 2,
        "explanation": "`const` prevents reassignment of the variable binding within its block scope."
    },
    {
        "id": "js-3", "skill": "JavaScript", "difficulty": "Medium",
        "question": "What does `Array.prototype.map()` return?",
        "options": [
            "Mutates the original array and returns its length",
            "A new array of the same length with transformed elements",
            "Only elements matching a boolean predicate",
            "A single accumulated value"
        ],
        "answer": 1,
        "explanation": "`map()` transforms each element without mutating the source array."
    },
    {
        "id": "js-4", "skill": "JavaScript", "difficulty": "Medium",
        "question": "Where can the `await` keyword be used in modern JavaScript?",
        "options": [
            "Inside any `for` loop",
            "Inside an `async` function (or top-level ES module)",
            "Only inside CSS stylesheets",
            "Only inside `JSON.parse()`"
        ],
        "answer": 1,
        "explanation": "`await` pauses execution until a Promise settles and is valid inside `async` functions or modules."
    },
    {
        "id": "js-5", "skill": "JavaScript", "difficulty": "Hard",
        "question": "What is a 'closure' in JavaScript?",
        "options": [
            "Closing the browser tab via code",
            "A function bundled with references to its surrounding lexical scope",
            "A syntax error caused by missing braces",
            "An empty Promise chain"
        ],
        "answer": 1,
        "explanation": "Closures let inner functions remember outer variables even after the outer function has returned."
    },

    # ---------- Aptitude ----------
    {
        "id": "apt-1", "skill": "Aptitude", "difficulty": "Easy",
        "question": "A product priced at 800 is increased by 25% and then decreased by 20%. What is the final price?",
        "options": ["800", "820", "760", "840"],
        "answer": 0,
        "explanation": "800 * 1.25 = 1000; then 1000 * 0.80 = 800. The percentage changes cancel out."
    },
    {
        "id": "apt-2", "skill": "Aptitude", "difficulty": "Easy",
        "question": "If A completes a task in 10 days and B completes it in 15 days, how long do they take working together?",
        "options": ["5 days", "6 days", "8 days", "12.5 days"],
        "answer": 1,
        "explanation": "Combined rate = 1/10 + 1/15 = 5/30 = 1/6 per day, so together they finish in 6 days."
    },
    {
        "id": "apt-3", "skill": "Aptitude", "difficulty": "Medium",
        "question": "A train 180 m long passes a pole in 9 seconds. What is its speed in km/h?",
        "options": ["54 km/h", "60 km/h", "72 km/h", "80 km/h"],
        "answer": 2,
        "explanation": "Speed = 180/9 = 20 m/s. Multiply by 18/5 => 20 * 3.6 = 72 km/h."
    },
    {
        "id": "apt-4", "skill": "Aptitude", "difficulty": "Medium",
        "question": "What is the probability of getting at least one head when tossing two fair coins?",
        "options": ["1/4", "1/2", "3/4", "1"],
        "answer": 2,
        "explanation": "Outcomes are {HH, HT, TH, TT}. Three out of four contain at least one head (3/4)."
    },
    {
        "id": "apt-5", "skill": "Aptitude", "difficulty": "Hard",
        "question": "Find the next number in the series: 2, 6, 12, 20, 30, __",
        "options": ["40", "42", "44", "48"],
        "answer": 1,
        "explanation": "Differences are +4, +6, +8, +10, so the next difference is +12 => 30 + 12 = 42."
    },

    # ---------- Communication ----------
    {
        "id": "com-1", "skill": "Communication", "difficulty": "Easy",
        "question": "In behavioral interviews, what does the 'R' in the STAR method stand for?",
        "options": ["Reason", "Result", "Requirement", "Review"],
        "answer": 1,
        "explanation": "STAR = Situation, Task, Action, Result — always end with measurable impact."
    },
    {
        "id": "com-2", "skill": "Communication", "difficulty": "Easy",
        "question": "Which practice makes your explanation of a college project stand out to interviewers?",
        "options": [
            "Reading your README word-for-word",
            "Stating the problem, your exact contribution, tech choices, and measurable outcome",
            "Listing every library installed in requirements.txt",
            "Speaking as fast as possible"
        ],
        "answer": 1,
        "explanation": "Concise problem -> approach -> impact storytelling shows ownership and clarity."
    },
    {
        "id": "com-3", "skill": "Communication", "difficulty": "Medium",
        "question": "If an interviewer asks a question you genuinely don't know, what is the strongest response?",
        "options": [
            "Bluff confidently until they move on",
            "Stay silent",
            "Be honest, then walk through how you would reason about or verify the answer",
            "Change the topic immediately"
        ],
        "answer": 2,
        "explanation": "Honesty combined with structured problem-solving signals coachability and maturity."
    },
    {
        "id": "com-4", "skill": "Communication", "difficulty": "Medium",
        "question": "In a professional email following up after an interview, what is most effective?",
        "options": [
            "Sending 5 reminders within 2 hours",
            "A brief thank-you referencing a key discussion point and reiterating interest",
            "Using all-caps subject lines",
            "Writing a 2-page autobiography"
        ],
        "answer": 1,
        "explanation": "Short, tailored, polite follow-ups leave a memorable and professional impression."
    },
    {
        "id": "com-5", "skill": "Communication", "difficulty": "Hard",
        "question": "When presenting a technical insight to non-technical stakeholders, you should:",
        "options": [
            "Lead with matrix algebra derivations",
            "Lead with the business recommendation, then back it up with simple visual evidence",
            "Hide uncertainty completely",
            "Avoid summarizing key takeaways"
        ],
        "answer": 1,
        "explanation": "Executive communication puts the conclusion first (pyramid principle) and translates jargon into impact."
    },
]

QUESTIONS_BY_ID: dict[str, dict] = {q["id"]: q for q in QUIZ_BANK}


def get_available_quiz_skills() -> list[str]:
    seen = []
    for q in QUIZ_BANK:
        if q["skill"] not in seen:
            seen.append(q["skill"])
    return seen


def get_questions_by_skill(skill: str) -> list[dict]:
    return [q for q in QUIZ_BANK if q["skill"].lower() == skill.lower()]


def build_adaptive_quiz(
    latest_prediction: dict | None = None,
    requested_skill: str | None = None,
    requested_role: str | None = None,
    num_questions: int = 10,
) -> dict:
    """
    Build a personalized MCQ quiz based on the student's latest placement prediction,
    skill gaps, weak academic scores, or a manually chosen skill/role.
    """
    rng = random.Random()
    num_questions = max(5, min(15, num_questions))

    # Mode 1: Focused single-skill practice quiz
    if requested_skill and requested_skill.lower() != "all":
        pool = get_questions_by_skill(requested_skill)
        if pool:
            selected = list(pool)
            rng.shuffle(selected)
            return {
                "quiz_mode": "skill",
                "target_role": (latest_prediction or {}).get("target_role") or "General Skill Prep",
                "focus_skills": [pool[0]["skill"]],
                "reason": f"Focused mastery quiz on {pool[0]['skill']}.",
                "question_ids": [q["id"] for q in selected[:num_questions]],
            }

    # Mode 2: Adaptive quiz driven by latest prediction + skill gaps
    target_role = requested_role or (latest_prediction or {}).get("target_role") or "Data Analyst"
    if target_role not in JOB_ROLES:
        target_role = "Data Analyst"

    priority_skills: list[str] = []
    reasons: list[str] = []

    if latest_prediction and not requested_role:
        gaps = latest_prediction.get("skill_gaps") or []
        if gaps:
            sorted_gaps = sorted(gaps, key=lambda g: g.get("gap", 0), reverse=True)
            for g in sorted_gaps:
                skill = g.get("skill")
                if skill and skill not in priority_skills:
                    priority_skills.append(skill)
            if priority_skills:
                reasons.append(f"top skill gaps ({', '.join(priority_skills[:3])})")

        # Weak academic signals from prediction
        if float(latest_prediction.get("coding_score") or 100) < 70:
            for s in ("DSA", "Python"):
                if s not in priority_skills:
                    priority_skills.append(s)
            reasons.append("coding score below 70")
        if float(latest_prediction.get("aptitude_score") or 100) < 70:
            if "Aptitude" not in priority_skills:
                priority_skills.append("Aptitude")
            reasons.append("aptitude score below 70")
        if float(latest_prediction.get("communication_score") or 100) < 70:
            if "Communication" not in priority_skills:
                priority_skills.append("Communication")
            reasons.append("communication score below 70")

    # Ensure role's core skills are always included
    role_skills = list(JOB_ROLES[target_role]["required_skills"].keys())
    for s in role_skills:
        if s not in priority_skills:
            priority_skills.append(s)

    # Round-robin pick from prioritized skills so the quiz is balanced and targeted
    selected: list[dict] = []
    used_ids: set[str] = set()

    # If the student has gaps, bias toward harder/medium questions when readiness is already high
    readiness = float((latest_prediction or {}).get("role_readiness_pct") or 50)
    buckets = {}
    for skill in priority_skills:
        qs = get_questions_by_skill(skill)
        rng.shuffle(qs)
        if readiness >= 75:
            diff_order = {"Hard": 0, "Medium": 1, "Easy": 2}
        else:
            diff_order = {"Easy": 0, "Medium": 1, "Hard": 2}
        qs.sort(key=lambda q: diff_order.get(q["difficulty"], 1))
        buckets[skill] = qs

    # Take up to 2 rounds across priority skills first (heavily favoring top 3 gaps)
    top_priority = priority_skills[:4]
    while len(selected) < num_questions:
        progressed = False
        for skill in top_priority:
            if len(selected) >= num_questions:
                break
            pool = [q for q in buckets.get(skill, []) if q["id"] not in used_ids]
            if pool:
                chosen = pool[0]
                selected.append(chosen)
                used_ids.add(chosen["id"])
                progressed = True
        if not progressed:
            break

    # Fill any remaining slots from remaining role/priority skills
    if len(selected) < num_questions:
        for skill in priority_skills[4:] + ["Aptitude", "Communication"]:
            for q in buckets.get(skill, get_questions_by_skill(skill)):
                if len(selected) >= num_questions:
                    break
                if q["id"] not in used_ids:
                    selected.append(q)
                    used_ids.add(q["id"])

    rng.shuffle(selected)
    focus_skills = []
    for q in selected:
        if q["skill"] not in focus_skills:
            focus_skills.append(q["skill"])

    if reasons and not requested_role:
        reason_text = f"Personalized from your {target_role} prediction focusing on " + "; ".join(reasons) + "."
        mode = "adaptive"
    elif requested_role:
        reason_text = f"Role readiness quiz covering core skills for {target_role}."
        mode = "role"
    else:
        reason_text = f"Recommended baseline quiz for {target_role}. Run the Analyzer first for gap-targeted questions."
        mode = "role"

    return {
        "quiz_mode": mode,
        "target_role": target_role,
        "focus_skills": focus_skills,
        "reason": reason_text,
        "question_ids": [q["id"] for q in selected],
    }


def hydrate_questions(question_ids: list[str], include_answers: bool = False) -> list[dict]:
    items = []
    for idx, qid in enumerate(question_ids, start=1):
        q = QUESTIONS_BY_ID.get(qid)
        if not q:
            continue
        item = {
            "number": idx,
            "id": q["id"],
            "skill": q["skill"],
            "difficulty": q["difficulty"],
            "question": q["question"],
            "options": q["options"],
        }
        if include_answers:
            item["answer"] = q["answer"]
            item["explanation"] = q["explanation"]
        items.append(item)
    return items


def grade_quiz(question_ids: list[str], submitted_answers: dict[str, int | None]) -> dict:
    """Grade submitted answers server-side and compute per-skill breakdown."""
    details = []
    skill_stats: dict[str, dict] = {}
    correct_count = 0

    for idx, qid in enumerate(question_ids, start=1):
        q = QUESTIONS_BY_ID.get(qid)
        if not q:
            continue
        user_ans = submitted_answers.get(qid)
        is_correct = user_ans is not None and int(user_ans) == q["answer"]
        if is_correct:
            correct_count += 1

        sk = q["skill"]
        if sk not in skill_stats:
            skill_stats[sk] = {"skill": sk, "correct": 0, "total": 0}
        skill_stats[sk]["total"] += 1
        if is_correct:
            skill_stats[sk]["correct"] += 1

        details.append({
            "number": idx,
            "id": q["id"],
            "skill": sk,
            "difficulty": q["difficulty"],
            "question": q["question"],
            "options": q["options"],
            "correct_index": q["answer"],
            "selected_index": user_ans,
            "is_correct": is_correct,
            "explanation": q["explanation"],
        })

    total = len(details)
    accuracy_pct = round((correct_count / total) * 100, 1) if total else 0.0

    skill_breakdown = []
    weak_skills = []
    for st in skill_stats.values():
        pct = round((st["correct"] / st["total"]) * 100, 1) if st["total"] else 0.0
        row = {**st, "accuracy_pct": pct}
        skill_breakdown.append(row)
        if pct < 70:
            weak_skills.append(st["skill"])

    skill_breakdown.sort(key=lambda r: (r["accuracy_pct"], -r["total"]))

    if accuracy_pct >= 85:
        mastery_label = "Interview Ready"
        mastery_tone = "success"
    elif accuracy_pct >= 65:
        mastery_label = "Solid Progress"
        mastery_tone = "gold"
    elif accuracy_pct >= 40:
        mastery_label = "Building Momentum"
        mastery_tone = "warning"
    else:
        mastery_label = "Needs Focused Practice"
        mastery_tone = "danger"

    return {
        "score": correct_count,
        "total_questions": total,
        "accuracy_pct": accuracy_pct,
        "mastery_label": mastery_label,
        "mastery_tone": mastery_tone,
        "skill_breakdown": skill_breakdown,
        "weak_skills": weak_skills,
        "details": details,
    }
