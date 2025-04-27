;; -*- lexical-binding: t -*-

(defalias 'loop 'cl-loop)
(defalias 'first 'cl-first)
(defalias 'second 'cl-second)

(defvar warframe:relic-okay-buffers nil
  "List of buffers that have the $account.$era.OK files.")

(defvar warframe:accounts nil
  "List of known accounts.")

(defvar warframe:current-account nil
  "The currently chosen account.
`Warframe' will not pop an account/era selection if this is set.
The era is stored as a buffer-local variable in the account's
\".Primes\" buffer.")

(defvar warframe:current-era nil
  "The currently chosen era for the account this is set for.
This is a buffer local")
(make-variable-buffer-local 'warframe:current-era)
(setopt desktop-locals-to-save (cons 'warframe:current-era desktop-locals-to-save))

;; helper fn that does what Python's list[:n] does
(defun first-n (n list)
  (when (and (not (zerop n)) (not (null list)))
    (cons (first list) (first-n (1- n) (rest list)))))


(defun warframe:load-files ()
  "Load $account.Primes and $account.*.OK for all accounts we see.
Set up hooks so when I go to $account.$era.OK, it shows two
windows side by side, with $account.$era.OK on the right and
$account.Primes on the left.
"
  (let* ((directory (file-name-directory (find-lisp-object-file-name 'warframe:load-files 'defun)))
         ;; Find all *.Primes files, we then extract the accounts from that
         (primes-files (directory-files directory nil "[^.]+\\.Primes$")))
    (setq warframe:accounts (mapcar (lambda (filename)
                                      (string-match "^\\([^.]+\\)" filename)
                                      (match-string 1 filename))
                                    primes-files))
    ;; Now load files.
    (loop for account in warframe:accounts
          do (save-excursion
               (set-buffer (find-file-noselect (concat directory account ".Primes")))
               (when (not (eq major-mode 'warframe-mode))
                 (warframe-mode)))
          do (loop for era in '("LITH" "MESO" "NEO" "AXI")
                   do (let ((okay-filename (concat directory account "." era ".OK")))
                        (add-to-list 'warframe:relic-okay-buffers (save-excursion
                                                                    (set-buffer (find-file-noselect okay-filename))
                                                                    (warframe-mode)
                                                                    (current-buffer))))))
    )
  )

(defun warframe:setup-display ()
  "Changes current windows configuration to match config.
Compares current configuration to the one we want, does minimal
changes to match them."
  ;; First, set the buffers that need to be left and right.
  (let* ((left-buffer (get-buffer (concat warframe:current-account ".Primes")))
         (right-buffer (get-buffer (with-current-buffer left-buffer
                                     (concat warframe:current-account "."
                                             (upcase (progn (when (null warframe:current-era) (warframe:switch-era))
                                                            warframe:current-era))
                                             ".OK"))))
         (window-list (window-list)))
    (when (/= (length window-list) 2)
      ;; We don't have two windows.  Delete all windows save one, then split
      (delete-other-windows)
      (split-window-horizontally)
      (setq window-list (window-list)))
    ;; We have two windows.  Check they are side-by-side.
    (when (or (not (eq (frame-first-window) (first window-list)))
              (not (eq (window-in-direction 'right (frame-first-window) nil -1 nil :no-mini) (second window-list))))
      ;; Nope, not side-by-side.  Delete all, split.
      (delete-other-windows)
      (split-window-horizontally)
      (setq window-list (window-list)))
    ;; Two side-by-side windows: Check they're balanced: difference in width needs to be 1 or less characters
    (when (not (<= (abs (- (window-body-width (first window-list)) (window-body-width (second window-list)))) 1))
      ;; Nope, not balanced.  Balance them.
      (balance-windows))
    ;; Finally, we're sure we have two side-by-side balanced windows.  Make sure they have the right buffers.
    (select-window (second window-list))
    (switch-to-buffer right-buffer)
    (select-window (first window-list))
    (switch-to-buffer left-buffer)
    )
  )

(defun warframe::choose-account ()
  (let ((completion-ignore-case t))
    (completing-read "Warframe Account: " warframe:accounts nil t nil nil "HankSnake")))

(defun warframe:switch-account (&optional ignore-mode)
  "Switch the account that should be displayed.
Calls `warframe:switch-era' to select the era of relics to show.
Then arranges the display as I like it: primes and parts on the
left, relics on the right."
  (interactive)
  ;; Only do this if we're in one of our buffers.  Check major-mode.
  (when (or ignore-mode
            (eq major-mode 'warframe-mode))
    (let ((account (warframe::choose-account)))
      (when (not (equal warframe:current-account account))
        (setq warframe:current-account account)
        (warframe:switch-era t ignore-mode))
      (when (not ignore-mode)
        (warframe:setup-display))
      )
    )
  )


(defun warframe::choose-era ()
  (let ((completion-ignore-case t))
    (completing-read "Warframe Relic Era: " '("Lith" "Meso" "Neo" "Axi") nil t nil nil "Lith")))

(defun warframe:switch-era (&optional keep-window-configuration ignore-mode)
  "Switch the era associated with this *.Primes buffer.
`keep-window-configuration', if set, means we don't call setup-display at the end."
  (interactive)
  (when (or ignore-mode
            (eq major-mode 'warframe-mode))
    (let ((era (warframe::choose-era)))
      (with-current-buffer (concat warframe:current-account ".Primes")
        (setq warframe:current-era era))
      (if keep-window-configuration
          era
        ;; change windows so the right window has the relics of the current account and this era
        (warframe:setup-display)
        )
      )
    )
  )

(defun warframe:add-prime-component ()
  (interactive)
  )

(defun warframe:run-update ()
  (interactive)
  )

(defvar warframe-mode-map (make-sparse-keymap)
  "Keymap for warframe-mode")

;; Keys:
(define-key warframe-mode-map (kbd "C-c C-a") 'warframe:switch-account)
(define-key warframe-mode-map (kbd "C-c C-e") 'warframe:switch-era)
(define-key warframe-mode-map (kbd "C-c +") 'warframe:add-prime-component)
(define-key warframe-mode-map (kbd "C-c C-u") 'warframe:run-update)

(defface bold-red
  '((t :inherit bold :foreground "#ff0000"))
  "Bold red text.")
(defface bold-green
  '((t :inherit bold :foreground "#00aa00"))
  "Bold green text.")

(defun warframe:highlight-Primes ()
  ;; The current buffer has been loaded fresh, or reverted because the
  ;; file has changed.  Highlight what's needed.
  (save-excursion
    (beginning-of-buffer)
    (while (search-forward "[D]" nil t)
      (put-text-property (save-excursion
                           (if (search-backward "|" (point-at-bol) t)
                               (progn
                                 (1+ (point)))
                             (point-at-bol)))
                         (- (point) 4)
                         'face 'bold-green)
      '(put-text-property (- (point) 2) (- (point) 1) 'face 'bold-green)))
  (save-excursion
    (beginning-of-buffer)
    (while (search-forward "[C]" nil t)
      (put-text-property (save-excursion
                           (if (search-backward "|" (point-at-bol) t)
                               (progn
                                 (1+ (point)))
                             (point-at-bol)))
                         (- (point) 4)
                         'face 'bold-green)
      '(put-text-property (- (point) 2) (- (point) 1) 'face 'bold-green)))
  (save-excursion
    (beginning-of-buffer)
    (while (search-forward "[V]" nil t)
      (put-text-property (save-excursion
                           (if (search-backward "|" (point-at-bol) t)
                               (progn
                                 (1+ (point)))
                             (point-at-bol)))
                         (- (point) 4)
                         'face 'bold-red)
      '(put-text-property (- (point) 2) (- (point) 1) 'face 'bold-red)
      ))
  (save-excursion
    (beginning-of-buffer)
    (while (search-forward "[D V]" nil t)
      (put-text-property (save-excursion
                           (if (search-backward "|" (point-at-bol) t)
                               (progn
                                 (1+ (point)))
                             (point-at-bol)))
                         (- (point) 6)
                         'face 'bold-green)

      '(put-text-property (- (point) 4) (- (point) 3) 'face 'bold-green)
      '(put-text-property (- (point) 2) (- (point) 1) 'face 'bold-red)
      ))
  (save-excursion
    (beginning-of-buffer)
    (while (search-forward "[C V]" nil t)
      (put-text-property (save-excursion
                           (if (search-backward "|" (point-at-bol) t)
                               (progn
                                 (1+ (point)))
                             (point-at-bol)))
                         (- (point) 6)
                         'face 'bold-green)

      '(put-text-property (- (point) 4) (- (point) 3) 'face 'bold-green)
      '(put-text-property (- (point) 2) (- (point) 1) 'face 'bold-red)
      ))
  (set-buffer-modified-p nil)
  )

(defun warframe:after-revert-hook ()
  (warframe:highlight-Primes))

(add-hook 'after-revert-hook #'warframe:after-revert-hook)

(define-derived-mode warframe-mode fundamental-mode "Warframe" nil
  :interactive nil
  ;; Body: We set all such buffers to auto-revert, but that may
  ;; change.  Currently, there are only *.Primes (with list of Prime
  ;; parts) and $ERA.OK (with lists of relics that need no upgrading)
  ;; buffers, and these all need to auto revert.
  (auto-revert-mode)
  ;; Highlight stuff
  (warframe:highlight-Primes)
  ;; Do not do electric-indent.  It actually sucks as a global mode
  ;; and should default to OFF
  (electric-indent-local-mode -1)
  )

(defun Warframe ()
  (interactive)
  (warframe:load-files)
  (when (not warframe:current-account)
    (warframe:switch-account t))
  (warframe:setup-display))
