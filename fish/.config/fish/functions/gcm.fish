function gcm --description 'Interactive conventional commit helper'
    if not command --query gum
        printf '%s\n' 'Error: gum is required.' >&2
        return 1
    end

    if not git rev-parse --git-dir >/dev/null 2>&1
        gerror 'Not in a Git repository.' >&2
        return 1
    end

    set --local staged_files (git --no-pager diff --cached --name-status)
    or return $status
    if not set --query staged_files[1]
        gerror 'No files are staged.' >&2
        return 1
    end

    printf '%s\n' 'Staged files:' $staged_files

    set --local commit_type (gchoose fix feat docs style refactor perf test build ci chore revert)
    or return 1

    set --local scope (gum input --placeholder scope)
    or return 1

    set --local prefix "$commit_type"
    if test -n "$scope"
        set prefix "$prefix($scope)"
    end
    set prefix "$prefix: "

    set --local summary (gum input --value "$prefix" --placeholder 'Summary of this change')
    or return 1

    if test -z "$(string trim -- "$summary")"; or test "$summary" = "$prefix"
        gerror 'A commit summary is required.' >&2
        return 1
    end

    set --local description (gum write --placeholder 'Details of this change' | string collect)
    set --local prompt_status $pipestatus[1]
    if test "$prompt_status" -ne 0
        return "$prompt_status"
    end

    gconfirm 'Commit staged changes?'
    or return 1

    if test -n "$description"
        git commit --message "$summary" --message "$description"
    else
        git commit --message "$summary"
    end
end
