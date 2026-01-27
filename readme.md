Linux Commands:

ls - List directory contents (use ls -la for detailed view including hidden files | e.g., ls directory_name)
cd - Change directory (e.g., cd /home/user/documents   |   cd ~   change the pwd to the current user's home directory)
pwd - Print working directory (shows your current location using an absolute path)
mkdir - Make directory and has options such as -p(creates parent directories) -m(set file permissions) and -v (e.g., mkdir new_folder)
rm - Remove files or directories (use rm -rf for directories | rm -i prompts a confirmation before deletion)
cp - Copy files or directories (e.g., cp file.txt backup.txt | cp -r used to copy directories and their contents)
mv - Move or rename files (e.g., mv old.txt new.txt  | mv -f to overwrite existing destination files without asking for confirmation)
grep - Search for patterns in files (e.g., grep "error" logfile.txt | ls -l | grep "filename" used to filter output through piping)
chmod - Change file permissions (e.g., chmod 755 script.sh  |  4-r Read 2-w Write 1-X Execute)
sudo - Execute command with superuser privileges (e.g., sudo -l lists the commands the user is allowed to run on the current host) 

Git Commands:

git clone - Create a local copy(clone) of an existing git repository (e.g., git clone https://github.com/user/repo.git)
git status - Show the working tree status, staged changes and unstaged changes
git add - Stage changes for commit (e.g., git add . for all changes | git add -A stage all changes in the entire repo even deletions)
git commit - Record changes to the repository (e.g., git commit -m "message" | "-m" allows you to provide the commit message inline without opening a text editor)
git push - Upload local commits to remote repository (e.g., git push origin main | git push --force overwriting changes in the remote repository)
