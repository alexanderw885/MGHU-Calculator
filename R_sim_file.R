sim.reward<-function(instance, data, min, max)
{
  print(data)
  for (i in 0:num.drops(min, max))
  {
    if (data$chance[1] == 1)
      instance$data$name[1] <- instance$data$name[1] + data$amount[1]
  }
  print (instance)
}

num.drops <- function(min, max)
{
  out <- min
  while ( out < max)
  {
    if (runif(1) <= 22/32)
      out <- out + 1
    else
      break
  }
  out
}

prepare.data<-function(filename)
{
  n<-5000
  
  # create dataframe to hold simulations
  real.data <- read.table(file=filename,
                          sep=',',
                          header=TRUE)
  names <- unique(real.data$name)
  sims <- data.frame(matrix(0, n, length(names)))
  colnames(sims) <- names

 
  sim.reward(sims[1,], real.data, 4, 8)
  
  
  sims
}

test <- prepare.data('/home/alex/Documents/private-git/MH drop rate calculator/drop_data/A')

